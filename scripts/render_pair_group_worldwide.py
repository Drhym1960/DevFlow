#!/usr/bin/env python3
"""Produce the 16:9 Pair Group Worldwide Facebook promo through the studio compositor."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cinematic_promo import render
from make_music_bed import main as make_music
from make_pair_group_cards import main as make_cards

ROOT = Path(__file__).resolve().parents[1]
CAMP = ROOT / "public" / "campaigns" / "pair-group-worldwide"
AUDIO = CAMP / "audio"
PUBLIC_OUT = ROOT / "public" / "demos" / "pair-group-worldwide.mp4"
DATA_OUT = ROOT / "data" / "renders" / "pair-group-worldwide" / "ad.mp4"

SCENES = [
    {"still": "card-globe.png", "duration": 3.50, "ken": "in", "caption": "What if you could make a new friend anywhere in the world?"},
    {"still": "card-smiles.png", "duration": 3.50, "ken": "left", "caption": "Someone from a different country, culture and background?"},
    {"still": "card-title.png", "duration": 8.00, "ken": "out", "caption": "Welcome to Pair Group Worldwide, where strangers become friends and borders don't matter!"},
    {"still": "card-step-upload.png", "duration": 4.30, "ken": "in", "caption": "Simply upload your picture."},
    {"still": "card-step-paired.png", "duration": 4.40, "ken": "right", "caption": "Let our admin pair you with another member."},
    {"still": "card-step-chat.png", "duration": 4.30, "ken": "in", "caption": "And start building a genuine international friendship!"},
    {"still": "card-group.png", "duration": 9.20, "ken": "in", "caption": "Whether you're in America, Canada, Brazil, Korea, Nigeria, the UK or anywhere in the world, your next friendship could be just one pairing away!"},
    {"still": "card-finale.png", "duration": 2.80, "ken": "out", "caption": "Join Pair Group Worldwide today!"},
]

VOICE = [
    ("vo1.mp3", 7.00, 1.0),
    ("vo2.mp3", 8.00, 1.0),
    ("vo3a.mp3", 4.30, 1.0),
    ("vo3b.mp3", 4.40, 1.0),
    ("vo3c.mp3", 4.30, 1.0),
    ("vo4.mp3", 9.20, 9.432 / 9.20),
    ("vo5.mp3", 2.80, 1.0),
]


def run(args: list[str]) -> None:
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-1200:] or " ".join(args))


def probe(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    )
    return float(out.strip())


def build_voice() -> Path:
    parts: list[Path] = []
    for i, (name, dur, tempo) in enumerate(VOICE):
        src = AUDIO / name
        dest = AUDIO / f"pad-{i}.wav"
        filt = []
        if tempo and abs(tempo - 1) > 0.01:
            filt.append(f"atempo={tempo:.4f}")
        filt.append(f"apad=whole_dur={dur:.3f}")
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(src),
                "-af",
                ",".join(filt),
                "-t",
                f"{dur:.3f}",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(dest),
            ]
        )
        parts.append(dest)
    lst = AUDIO / "voice-list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    voice = AUDIO / "voice.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "pcm_s16le", str(voice)])
    return voice


def ts(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def build_srt() -> Path:
    cues = [
        (0.10, 3.26, "What if you could make a new friend anywhere in the world?"),
        (3.30, 6.90, "Someone from a different country, culture and background?"),
        (7.20, 12.40, "Welcome to Pair Group Worldwide, where strangers become friends and borders don't matter!"),
        (15.10, 17.40, "Simply upload your picture."),
        (19.40, 22.20, "Let our admin pair you with another member."),
        (23.80, 27.40, "And start building a genuine international friendship!"),
        (28.20, 32.40, "Whether you're in America, Canada, Brazil, Korea, Nigeria,"),
        (32.40, 36.80, "the UK or anywhere in the world, your next friendship could be just one pairing away!"),
        (37.30, 39.80, "Join Pair Group Worldwide today!"),
    ]
    lines = []
    for i, (a, b, text) in enumerate(cues, 1):
        lines.append(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n")
    path = AUDIO / "captions.srt"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main() -> None:
    make_cards()
    make_music()
    voice = build_voice()
    srt = build_srt()
    manifest = CAMP / "manifest.json"
    payload = {
        "width": 1920,
        "height": 1080,
        "fps": 25,
        "audio": str(voice),
        "music": str(AUDIO / "music.wav"),
        "subtitles": str(srt),
        "fontsdir": "/usr/share/fonts/truetype/macos",
        "scenes": [
            {**scene, "still": str(CAMP / scene["still"])}
            for scene in SCENES
        ],
    }
    manifest.write_text(json.dumps(payload, indent=2))
    for dest in (PUBLIC_OUT, DATA_OUT):
        dest.parent.mkdir(parents=True, exist_ok=True)
        render(manifest, dest)
        print("wrote", dest, "duration", probe(dest))


if __name__ == "__main__":
    main()
