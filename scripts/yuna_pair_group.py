#!/usr/bin/env python3
"""Pair Group Worldwide in the Yuna Han lookbook format: 9:16, 40s, PIP stills, gold captions."""

from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CAMP = ROOT / "public" / "campaigns" / "pair-group-worldwide"
POSE = CAMP / "yuna"
AUDIO = CAMP / "audio"
OUT = ROOT / "public" / "demos" / "pair-group-worldwide-yuna.mp4"

W, H, FPS = 1080, 1920, 30
DURATION = 40.0
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

# Shot grammar copied from the Yuna fashion demo, stretched across the locked VO.
SHOTS = [
    (0.00, 3.50, "walk"),
    (3.50, 7.00, "turn"),
    (7.00, 12.40, "point"),
    (12.40, 15.10, "face"),
    (15.10, 19.30, "point"),
    (19.30, 23.70, "walk"),
    (23.70, 28.00, "hands"),
    (28.00, 33.00, "walk"),
    (33.00, 37.20, "turn"),
    (37.20, 40.00, "gesture"),
]

PIP = [
    (3.50, 7.00, "card-globe.png", "portrait"),
    (7.00, 15.10, "card-title.png", "wide"),
    (15.10, 19.30, "card-step-upload.png", "wide"),
    (19.30, 23.70, "card-step-paired.png", "wide"),
    (23.70, 28.00, "card-step-chat.png", "wide"),
    (28.00, 37.20, "card-group.png", "portrait"),
    (37.20, 40.00, "card-finale.png", "wide"),
]

CAPTIONS = [
    (0.10, 3.26, "FRIENDSHIP", "What if you could make a new friend anywhere in the world?"),
    (3.30, 6.90, "ANYWHERE", "Someone from a different country, culture and background?"),
    (7.20, 12.40, "PAIR GROUP WORLDWIDE", "Where strangers become friends and borders don't matter."),
    (15.10, 17.40, "1. UPLOAD", "Simply upload your picture."),
    (19.40, 22.20, "2. GET PAIRED", "Let our admin pair you with another member."),
    (23.80, 27.40, "3. CHAT", "And start building a genuine international friendship!"),
    (28.20, 32.40, "WORLDWIDE", "Whether you're in America, Canada, Brazil, Korea, Nigeria,"),
    (32.40, 36.80, "ONE PAIRING", "the UK or anywhere in the world, your next friendship could be just one pairing away!"),
    (37.30, 39.80, "JOIN US TODAY", "Join Pair Group Worldwide today!"),
]

VOWEL_VISEME = {"a": "wide", "e": "open", "i": "open", "o": "oh", "u": "oh", "y": "open"}


def load_cover(path: Path, tw: int, th: int, bias_y: float = 0.12) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x = max(0, (nw - tw) // 2)
    y = max(0, int((nh - th) * bias_y))
    y = min(y, max(0, nh - th))
    return np.asarray(im.crop((x, y, x + tw, y + th)), dtype=np.float32)


def pip_image(path: Path, kind: str) -> Image.Image:
    im = Image.open(path).convert("RGB")
    box = (360, 540) if kind == "portrait" else (520, 292)
    scale = max(box[0] / im.width, box[1] / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x = max(0, (nw - box[0]) // 2)
    y = max(0, (nh - box[1]) // 2)
    crop = im.crop((x, y, x + box[0], y + box[1]))
    card = Image.new("RGB", (box[0] + 16, box[1] + 16), (18, 16, 14))
    card.paste(crop, (8, 8))
    return card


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


def word_timeline(frames: int) -> list[str]:
    out = ["closed"] * frames
    for start, end, _kicker, line in CAPTIONS:
        words = [w for w in re.findall(r"[A-Za-z']+", line) if w]
        if not words:
            continue
        span = max(0.05, end - start)
        weights = [max(3, len(w)) for w in words]
        total = sum(weights)
        t = start
        for word, weight in zip(words, weights):
            dur = span * (weight / total)
            vis = viseme_for_word(word)
            a = max(0, int(t * FPS))
            b = min(frames, int((t + dur) * FPS))
            for i in range(a, b):
                out[i] = vis
            t += dur
    return out


def blink_mask(frames: int) -> np.ndarray:
    mask = np.zeros(frames, dtype=np.float32)
    for t0 in (2.6, 6.1, 11.2, 16.2, 21.4, 26.6, 31.3, 35.8):
        a = int(t0 * FPS)
        if 0 <= a < frames:
            mask[a] = 0.45
        for i in range(a + 1, int((t0 + 0.09) * FPS)):
            if 0 <= i < frames:
                mask[i] = 1.0
        b = int((t0 + 0.09) * FPS)
        if 0 <= b < frames:
            mask[b] = 0.4
    return mask


def mix(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    t = float(np.clip(t, 0.0, 1.0))
    return a * (1.0 - t) + b * t


def ken_burns(frame: np.ndarray, t_in_shot: float, shot_len: float) -> np.ndarray:
    zoom = 1.0 + 0.07 * min(1.0, t_in_shot / max(0.4, shot_len))
    sh, sw = frame.shape[:2]
    cw, ch = int(sw / zoom), int(sh / zoom)
    pan = 0.42 + 0.16 * math.sin(t_in_shot * 0.35)
    x0 = int((sw - cw) * pan)
    y0 = int((sh - ch) * 0.28)
    x0 = min(max(0, x0), max(0, sw - cw))
    y0 = min(max(0, y0), max(0, sh - ch))
    crop = frame[y0 : y0 + ch, x0 : x0 + cw]
    return np.asarray(Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BILINEAR), dtype=np.float32)


def caption_at(t: float) -> tuple[str, str] | None:
    for a, b, kicker, line in CAPTIONS:
        if a <= t <= b:
            return kicker, line
    return None


def pip_at(t: float) -> tuple[str, str] | None:
    for a, b, name, kind in PIP:
        if a <= t < b:
            return name, kind
    return None


def shot_at(t: float) -> tuple[float, float, str]:
    for a, b, name in SHOTS:
        if a <= t < b:
            return a, b, name
    return SHOTS[-1]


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
    return lines[:2]


def presenter_still(poses: dict[str, np.ndarray], shot: str, viseme: str, env: float, blink: float) -> np.ndarray:
    if shot == "face":
        closed = poses["face-closed"]
        target = poses.get(f"face-{viseme}", poses["face-open"])
        amount = 0.0 if env < 0.05 else 0.22 + env * 0.78
        if viseme == "closed":
            amount *= 0.3
        face = mix(closed, target, amount)
        if blink > 0:
            face = mix(face, poses["face-blink"], blink)
        return face
    if shot == "turn":
        amount = 0.0 if env < 0.06 else 0.25 + env * 0.75
        return mix(poses["turn"], poses["turn-open"], amount)
    if shot == "walk":
        return poses["walk-open"]
    if shot == "point":
        return poses["point"]
    if shot == "hands":
        return poses["hands"]
    return poses["gesture"]


def render() -> None:
    poses = {
        "walk-closed": load_cover(POSE / "pair-yuna-walk-closed.jpg", W, H, 0.08),
        "walk-open": load_cover(POSE / "pair-yuna-walk-open.jpg", W, H, 0.08),
        "turn": load_cover(POSE / "pair-yuna-turn.jpg", W, H, 0.10),
        "turn-open": load_cover(POSE / "pair-yuna-turn-open.jpg", W, H, 0.10),
        "point": load_cover(POSE / "pair-yuna-point.jpg", W, H, 0.08),
        "hands": load_cover(POSE / "pair-yuna-hands.jpg", W, H, 0.22),
        "gesture": load_cover(POSE / "pair-yuna-gesture.jpg", W, H, 0.08),
        "face-closed": load_cover(POSE / "pair-yuna-face-closed.jpg", W, H, 0.08),
        "face-open": load_cover(POSE / "pair-yuna-face-wide.jpg", W, H, 0.08),
        "face-wide": load_cover(POSE / "pair-yuna-face-wide.jpg", W, H, 0.08),
        "face-oh": load_cover(POSE / "pair-yuna-face-oh.jpg", W, H, 0.08),
        "face-blink": load_cover(POSE / "pair-yuna-face-blink.jpg", W, H, 0.08),
    }
    pips = {(name, kind): pip_image(CAMP / name, kind) for _, _, name, kind in PIP}
    voice = AUDIO / "voice.wav"
    music = AUDIO / "music.wav"
    frames = int(DURATION * FPS)
    env = audio_envelope(voice, frames)
    words = word_timeline(frames)
    blinks = blink_mask(frames)
    font = ImageFont.truetype(FONT, 26)
    serif = ImageFont.truetype(SERIF, 32)

    OUT.parent.mkdir(parents=True, exist_ok=True)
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
            str(OUT),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    assert ff.stdin is not None

    gold = (212, 168, 83, 255)
    cream = (244, 241, 234, 255)
    prev: np.ndarray | None = None
    prev_shot = ""
    fade_left = 0
    for i in range(frames):
        t = i / FPS
        start, end, shot = shot_at(t)
        still = presenter_still(poses, shot, words[i], float(env[i]), float(blinks[i]))
        live = ken_burns(still, t - start, max(0.4, end - start))
        shift = int(3 * math.sin(t * 1.8) + 4 * float(env[i]) * math.sin(t * 8.5))
        if shift:
            live = np.roll(live, shift, axis=0)
        if shot != prev_shot and prev is not None:
            fade_left = 8
        if fade_left > 0 and prev is not None:
            live = mix(prev, live, 1.0 - fade_left / 8.0)
            fade_left -= 1
        prev = live
        prev_shot = shot

        img = Image.fromarray(np.clip(live, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        overlay = pip_at(t)
        if overlay:
            card = pips[overlay]
            img.paste(card, (W - card.size[0] - 36, 220))
        draw = ImageDraw.Draw(img, "RGBA")
        draw.rectangle((0, H - 270, W, H), fill=(0, 0, 0, 150))
        cap = caption_at(t)
        if cap:
            kicker, line = cap
            draw.text((48, H - 230), kicker, font=font, fill=gold)
            lines = wrap(draw, line, serif, W - 96)
            y = H - 180
            for row in lines:
                draw.text((48, y), row, font=serif, fill=cream)
                y += 40
        ff.stdin.write(img.convert("RGB").tobytes())

    ff.stdin.close()
    err = ff.stderr.read().decode("utf-8", "ignore") if ff.stderr else ""
    if ff.wait() != 0:
        raise SystemExit(err[-1500:] or "ffmpeg failed")
    print(f"wrote {OUT} frames={frames}")


if __name__ == "__main__":
    render()
