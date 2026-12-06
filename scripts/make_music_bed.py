#!/usr/bin/env python3
"""Generate a 40-second uplifting cinematic music bed (no vocals)."""

from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "campaigns" / "pair-group-worldwide" / "audio" / "music.wav"
SR = 44100
DURATION = 40.0


def env(n: int, attack: float, release: float) -> np.ndarray:
    a = int(attack * SR)
    r = int(release * SR)
    e = np.ones(n, dtype=np.float64)
    if a > 0:
        e[:a] = np.linspace(0, 1, a)
    if r > 0:
        e[-r:] = np.linspace(1, 0, r)
    return e


def sine(freq: float, n: int) -> np.ndarray:
    t = np.arange(n) / SR
    return np.sin(2 * math.pi * freq * t)


def chord(freqs: list[float], n: int, amp: float) -> np.ndarray:
    mix = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        mix += sine(f, n) * (0.55 if i == 0 else 0.28)
        mix += sine(f * 2, n) * 0.08
    return mix * amp * env(n, 0.08, 0.25)


def main() -> None:
    n = int(DURATION * SR)
    out = np.zeros(n, dtype=np.float64)
    # Uplifting D major progression, 2s bars at 120 BPM
    progression = [
        [146.83, 185.00, 220.00],  # D
        [110.00, 146.83, 220.00],  # Bm
        [196.00, 246.94, 293.66],  # G
        [220.00, 277.18, 329.63],  # A
    ]
    bar = int(2.0 * SR)
    t0 = 0
    i = 0
    while t0 < n:
        freqs = progression[i % 4]
        take = min(bar, n - t0)
        out[t0 : t0 + take] += chord(freqs, take, 0.22)
        # High shimmer
        out[t0 : t0 + take] += sine(freqs[-1] * 2, take) * 0.04 * env(take, 0.2, 0.4)
        t0 += bar
        i += 1

    # Soft pulse every half-second
    pulse_len = int(0.08 * SR)
    for beat in np.arange(0, DURATION, 0.5):
        s = int(beat * SR)
        e = min(n, s + pulse_len)
        click = np.sin(2 * math.pi * 70 * np.arange(e - s) / SR) * env(e - s, 0.002, 0.07)
        out[s:e] += click * 0.09

    # Sparkle arpeggio
    notes = [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]
    step = int(0.25 * SR)
    for k, start in enumerate(range(0, n, step)):
        freq = notes[k % len(notes)]
        take = min(int(0.22 * SR), n - start)
        if take <= 0:
            break
        out[start : start + take] += sine(freq, take) * 0.05 * env(take, 0.01, 0.16)

    # Fade in / out
    fade_in = int(1.2 * SR)
    fade_out = int(2.4 * SR)
    out[:fade_in] *= np.linspace(0, 1, fade_in)
    out[-fade_out:] *= np.linspace(1, 0, fade_out)
    peak = np.max(np.abs(out)) or 1
    out = np.clip(out / peak * 0.55, -1, 1)
    stereo = np.column_stack((out, out * 0.97)).astype(np.float32)
    pcm = (stereo * 32767).astype(np.int16)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", OUT)


if __name__ == "__main__":
    main()
