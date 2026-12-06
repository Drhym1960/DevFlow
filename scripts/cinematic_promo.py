#!/usr/bin/env python3
"""Ken Burns compositor for photoreal studio stills + voice + music + subtitles."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def run(args: list[str]) -> None:
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-1200:] or " ".join(args))


def ken_burns(still: str, dest: Path, duration: float, width: int, height: int, fps: int, mode: str) -> None:
    over = 1.16
    sw = int(width * over)
    sh = int(height * over)
    sw -= sw % 2
    sh -= sh % 2
    frames = max(fps, int(round(duration * fps)))
    dur = frames / fps
    fade = min(0.22, dur / 5)
    if mode == "out":
        x = f"(iw-ow)*(1-t/{dur})/2"
        y = f"(ih-oh)*(1-t/{dur})/2"
    elif mode == "left":
        x = f"(iw-ow)*(1-t/{dur})"
        y = f"(ih-oh)/2"
    elif mode == "right":
        x = f"(iw-ow)*t/{dur}"
        y = f"(ih-oh)/2"
    else:
        x = f"(iw-ow)*t/{dur}/2"
        y = f"(ih-oh)*t/{dur}/2"
    vf = (
        f"scale={sw}:{sh}:force_original_aspect_ratio=increase,"
        f"crop={sw}:{sh},"
        f"crop={width}:{height}:x='{x}':y='{y}',"
        f"fps={fps},"
        f"fade=t=in:st=0:d={fade:.2f},"
        f"fade=t=out:st={dur - fade:.2f}:d={fade:.2f},"
        "format=yuv420p"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-framerate",
            str(fps),
            "-i",
            still,
            "-frames:v",
            str(frames),
            "-vf",
            vf,
            "-an",
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(dest),
        ]
    )


def render(manifest_path: Path, out_path: Path) -> None:
    data = json.loads(manifest_path.read_text())
    width = int(data.get("width", 1920))
    height = int(data.get("height", 1080))
    fps = int(data.get("fps", 25))
    scenes = data["scenes"]
    tmp = Path(tempfile.mkdtemp(prefix="cinematic-"))
    try:
        clips: list[Path] = []
        for i, scene in enumerate(scenes):
            dest = tmp / f"scene-{i:02d}.mp4"
            ken_burns(scene["still"], dest, float(scene["duration"]), width, height, fps, scene.get("ken", "in"))
            clips.append(dest)
        list_file = tmp / "list.txt"
        list_file.write_text("".join(f"file '{c}'\n" for c in clips))
        silent = tmp / "picture.mp4"
        total = sum(float(s["duration"]) for s in scenes)
        run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_file),
                "-r",
                str(fps),
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-t",
                f"{total:.3f}",
                str(silent),
            ]
        )
        voiced = tmp / "voiced.mp4"
        cmd = ["ffmpeg", "-y", "-i", str(silent)]
        filter_parts: list[str] = []
        audio = data.get("audio")
        music = data.get("music")
        maps = ["-map", "0:v:0"]
        if audio and music:
            cmd += ["-i", audio, "-i", music]
            filter_parts.append(
                f"[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{total:.3f},volume=1.35[vo];"
                f"[2:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{total:.3f},volume=0.18[m];"
                "[vo][m]amix=inputs=2:duration=longest:dropout_transition=2,alimiter=limit=0.95[a]"
            )
            maps += ["-map", "[a]"]
        elif audio:
            cmd += ["-i", audio]
            filter_parts.append("[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=1.2[a]")
            maps += ["-map", "[a]"]
        subs = data.get("subtitles")
        vf = []
        if subs:
            style = (
                "FontName=Inter,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00140A00,"
                "BackColour=&H80000000,Outline=2,Shadow=1,Alignment=2,MarginV=54,Bold=0"
            )
            fontsdir = data.get("fontsdir", "/usr/share/fonts/truetype/macos")
            escaped = str(Path(subs)).replace("\\", "\\\\").replace("'", r"\'")
            vf.append(f"subtitles='{escaped}':fontsdir={fontsdir}:force_style='{style}'")
        if filter_parts:
            cmd += ["-filter_complex", "".join(filter_parts)]
        if vf:
            cmd += ["-vf", ",".join(vf)]
        cmd += maps
        cmd += [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            "44100",
            "-b:a",
            "192k",
            "-t",
            f"{sum(float(s['duration']) for s in scenes):.3f}",
            "-movflags",
            "+faststart",
            str(voiced),
        ]
        run(cmd)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(voiced), str(out_path))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("out")
    args = parser.parse_args()
    render(Path(args.manifest), Path(args.out))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
