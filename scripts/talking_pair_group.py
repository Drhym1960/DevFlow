#!/usr/bin/env python3
"""On-camera Pair Group presenter: her mouth is locked to the studio voice-over."""

from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CAMP = ROOT / "public" / "campaigns" / "pair-group-worldwide"
TALK = CAMP / "talk"
AUDIO = CAMP / "audio"
OUT = ROOT / "public" / "demos" / "pair-group-worldwide-talking.mp4"
DATA_OUT = ROOT / "data" / "renders" / "pair-group-worldwide" / "talking.mp4"

W, H, FPS = 1920, 1080, 25
PW = 1020  # presenter column
DURATION = 40.0

SCENES = [
    (0.0, 3.5, "card-globe.png"),
    (3.5, 7.0, "card-smiles.png"),
    (7.0, 15.0, "card-title.png"),
    (15.0, 19.3, "card-step-upload.png"),
    (19.3, 23.7, "card-step-paired.png"),
    (23.7, 28.0, "card-step-chat.png"),
    (28.0, 37.2, "card-group.png"),
    (37.2, 40.0, "card-finale.png"),
]

VOWEL_VISEME = {
    "a": "wide",
    "e": "open",
    "i": "open",
    "o": "oh",
    "u": "oh",
    "y": "open",
}


def load_cover(path: Path, tw: int, th: int, bias_y: float = 0.08) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x = max(0, (nw - tw) // 2)
    y = max(0, int((nh - th) * bias_y))
    y = min(y, max(0, nh - th))
    return np.asarray(im.crop((x, y, x + tw, y + th)), dtype=np.float32)


def audio_envelope(audio: Path, frames: int) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(audio), "-f", "f32le", "-ac", "1", "-ar", "22050", "-"],
    )
    samples = np.frombuffer(raw, dtype=np.float32)
    win = max(1, len(samples) // frames)
    env = np.array(
        [float(np.sqrt(np.mean(chunk * chunk))) if len(chunk) else 0.0 for chunk in (samples[i * win : (i + 1) * win] for i in range(frames))],
        dtype=np.float32,
    )
    k = np.array([0.08, 0.12, 0.2, 0.24, 0.2, 0.12, 0.08], dtype=np.float32)
    env = np.convolve(env, k, mode="same")
    peak = float(env.max()) or 1.0
    return np.clip(env / peak, 0, 1)


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text(encoding="utf-8")
    cues = []
    blocks = re.split(r"\n\s*\n", text.strip())
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        m = re.search(r"(\d+):(\d+):(\d+),(\d+)\s+-->\s+(\d+):(\d+):(\d+),(\d+)", lines[1] if lines[0].isdigit() else lines[0])
        if not m:
            continue
        a = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        b = int(m[5]) * 3600 + int(m[6]) * 60 + int(m[7]) + int(m[8]) / 1000
        caption = " ".join(lines[2:] if lines[0].isdigit() else lines[1:])
        cues.append((a, b, caption))
    return cues


def viseme_for_word(word: str) -> str:
    letters = re.sub(r"[^a-z]", "", word.lower())
    if not letters:
        return "closed"
    if letters[0] in "mbp":
        return "closed"
    if "oo" in letters or "ou" in letters or "ow" in letters:
        return "oh"
    for ch in letters:
        if ch in VOWEL_VISEME:
            return VOWEL_VISEME[ch]
    return "open"


def word_timeline(cues: list[tuple[float, float, str]], frames: int) -> list[str]:
    out = ["closed"] * frames
    for start, end, caption in cues:
        words = [w for w in re.findall(r"[A-Za-z']+", caption) if w]
        if not words:
            continue
        span = max(0.05, end - start)
        weights = [max(3, len(w)) for w in words]
        total = sum(weights)
        t = start
        for word, w in zip(words, weights):
            dur = span * (w / total)
            vis = viseme_for_word(word)
            a = max(0, int(t * FPS))
            b = min(frames, int((t + dur) * FPS))
            for i in range(a, b):
                out[i] = vis
            t += dur
    return out


def blink_mask(frames: int) -> np.ndarray:
    mask = np.zeros(frames, dtype=np.float32)
    for t0 in (2.7, 6.05, 11.35, 16.15, 20.4, 25.7, 31.05, 35.4):
        for i in range(int(t0 * FPS), int((t0 + 0.09) * FPS)):
            if 0 <= i < frames:
                mask[i] = 1.0
        # ease in/out one frame
        a = int(t0 * FPS) - 1
        b = int((t0 + 0.09) * FPS)
        if 0 <= a < frames:
            mask[a] = 0.45
        if 0 <= b < frames:
            mask[b] = 0.4
    return mask


def gesture_weight(t: float) -> float:
    def window(a: float, b: float) -> float:
        if t < a or t > b:
            return 0.0
        edge = 0.35
        if t < a + edge:
            return (t - a) / edge
        if t > b - edge:
            return (b - t) / edge
        return 1.0

    return max(window(7.4, 12.6), window(37.15, 39.95))


def scene_at(t: float) -> str:
    for a, b, name in SCENES:
        if a <= t < b:
            return name
    return SCENES[-1][2]


def outline_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont, fill, stroke) -> None:
    x, y = xy
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        draw.text((x + dx, y + dy), text, font=font, fill=stroke)
    draw.text((x, y), text, font=font, fill=fill)


def wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:3]


def mix(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    t = float(np.clip(t, 0.0, 1.0))
    return a * (1.0 - t) + b * t


def presenter_frame(visemes: dict[str, np.ndarray], name: str, env: float, blink: float, gesture: float) -> np.ndarray:
    closed = visemes["closed"]
    target = visemes.get(name, visemes["open"])
    # Keep a little openness while speech is present so lips don't freeze.
    amount = 0.0 if env < 0.05 else 0.18 + env * 0.82
    if name == "closed":
        amount *= 0.35
    face = mix(closed, target, amount)
    if blink > 0:
        face = mix(face, visemes["blink"], blink)
    if gesture > 0:
        face = mix(face, visemes["gesture"], gesture * 0.85)
    return face


def render() -> None:
    visemes = {
        key: load_cover(TALK / f"{key}.jpg", PW, H, 0.06)
        for key in ("closed", "open", "wide", "oh", "blink", "gesture")
    }
    scenes = {name: load_cover(CAMP / name, W - PW, H, 0.0) for _, _, name in SCENES}
    voice = AUDIO / "voice.wav"
    music = AUDIO / "music.wav"
    cues = parse_srt(AUDIO / "captions.srt")
    frames = int(DURATION * FPS)
    env = audio_envelope(voice, frames)
    words = word_timeline(cues, frames)
    blinks = blink_mask(frames)
    font = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf", 30)
    kicker_font = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Bold.ttf", 18)
    caption_at = []
    for i in range(frames):
        t = i / FPS
        hit = next((c for c in cues if c[0] <= t <= c[1]), None)
        caption_at.append(hit[2] if hit else "")

    dest = OUT
    dest.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(voice),
            "-i",
            str(music),
            "-filter_complex",
            f"[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{DURATION:.3f},volume=1.45[vo];"
            f"[2:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{DURATION:.3f},volume=0.16[m];"
            "[vo][m]amix=inputs=2:duration=longest:dropout_transition=2,alimiter=limit=0.95[a]",
            "-map",
            "0:v:0",
            "-map",
            "[a]",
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
            f"{DURATION:.3f}",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    assert ff.stdin is not None

    gold = (212, 175, 55, 255)
    white = (255, 255, 255, 255)
    for i in range(frames):
        t = i / FPS
        g = gesture_weight(t)
        face = presenter_frame(visemes, words[i], float(env[i]), float(blinks[i]), g)
        # Live motion: tiny vertical nod with speech energy + slow breathe
        shift = int(3 * math.sin(t * 1.7) + 5 * float(env[i]) * math.sin(t * 9.0))
        if shift:
            face = np.roll(face, shift, axis=0)
        scene = scenes[scene_at(t)]
        zoom = 1.0 + 0.04 * ((t % 8) / 8.0)
        # light Ken Burns on the story panel
        sh, sw = scene.shape[:2]
        cw, ch = int(sw / zoom), int(sh / zoom)
        x0 = int((sw - cw) * (0.2 + 0.6 * ((i % 200) / 200)))
        y0 = int((sh - ch) * 0.35)
        x0 = min(max(0, x0), max(0, sw - cw))
        y0 = min(max(0, y0), max(0, sh - ch))
        panel = scene[y0 : y0 + ch, x0 : x0 + cw]
        panel = np.asarray(Image.fromarray(np.clip(panel, 0, 255).astype(np.uint8)).resize((W - PW, H), Image.Resampling.BILINEAR), dtype=np.float32)

        canvas = np.zeros((H, W, 3), dtype=np.float32)
        canvas[:, :PW] = face
        canvas[:, PW:] = panel
        # soft join
        fade = np.linspace(1, 0, 48, dtype=np.float32)
        canvas[:, PW - 48 : PW] = face[:, -48:] * fade[None, :, None] + panel[:, :48] * (1 - fade)[None, :, None]

        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(img, "RGBA")
        draw.rectangle((0, 0, W, 56), fill=(11, 28, 58, 210))
        draw.text((28, 18), "PAIR GROUP WORLDWIDE", font=kicker_font, fill=gold)
        draw.rectangle((0, H - 128, W, H), fill=(6, 10, 22, 195))
        caption = caption_at[i]
        if caption:
            lines = wrap(draw, caption, font, W - 80)
            y = H - 108
            for line in lines:
                outline_text(draw, (40, y), line, font, white, (10, 16, 28, 255))
                y += 36
        ff.stdin.write(img.convert("RGB").tobytes())

    ff.stdin.close()
    err = ff.stderr.read().decode("utf-8", "ignore") if ff.stderr else ""
    if ff.wait() != 0:
        raise SystemExit(err[-1500:] or "ffmpeg failed")
    DATA_OUT.parent.mkdir(parents=True, exist_ok=True)
    DATA_OUT.write_bytes(dest.read_bytes())
    print(f"wrote {dest} frames={frames}")


if __name__ == "__main__":
    render()
