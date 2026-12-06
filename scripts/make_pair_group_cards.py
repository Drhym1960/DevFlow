#!/usr/bin/env python3
"""Bake 1920x1080 Pair Group Worldwide title, step, and finale cards."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CAMP = ROOT / "public" / "campaigns" / "pair-group-worldwide"
W, H = 1920, 1080
GOLD = (212, 175, 55)
GOLD_HI = (255, 230, 160)
GOLD_DK = (140, 108, 28)
NAVY = (11, 28, 58)
MIST = (244, 241, 234)
WHITE = (255, 255, 255)


def font(path: Path | str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


CINZEL = CAMP / "fonts" / "Cinzel.ttf"
INTER_B = Path("/usr/share/fonts/truetype/macos/Inter-Bold.ttf")
INTER_M = Path("/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf")
INTER_R = Path("/usr/share/fonts/truetype/macos/Inter-Regular.ttf")


def cover(src: Path, size: tuple[int, int] = (W, H)) -> Image.Image:
    im = Image.open(src).convert("RGB")
    tw, th = size
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x = (nw - tw) // 2
    y = (nh - th) // 2
    return im.crop((x, y, x + tw, y + th))


def circle_portrait(src: Path, size: int) -> Image.Image:
    im = Image.open(src).convert("RGB")
    side = min(im.width, int(im.height * 0.58))
    left = (im.width - side) // 2
    top = int(im.height * 0.04)
    face = im.crop((left, top, left + side, top + side)).resize((size, size), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((6, 6, size - 7, size - 7), fill=255)
    out.paste(face, (0, 0), mask)
    ring = ImageDraw.Draw(out)
    ring.ellipse((2, 2, size - 3, size - 3), outline=GOLD + (255,), width=8)
    ring.ellipse((10, 10, size - 11, size - 11), outline=GOLD_HI + (180,), width=2)
    return out


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def draw_gold_3d(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, fnt: ImageFont.FreeTypeFont, depth: int = 12) -> None:
    x, y = xy
    for i in range(depth, 0, -1):
        draw.text((x + i, y + i), text, font=fnt, fill=(18, 26, 46))
    draw.text((x - 1, y - 2), text, font=fnt, fill=GOLD_HI)
    draw.text((x, y), text, font=fnt, fill=GOLD)


def centered(draw: ImageDraw.ImageDraw, y: int, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    tw, th = text_size(draw, text, fnt)
    return (W - tw) // 2, y


def shade_bottom(im: Image.Image, start: float = 0.55) -> Image.Image:
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pix = overlay.load()
    y0 = int(H * start)
    for y in range(y0, H):
        a = int(210 * (y - y0) / max(1, H - y0))
        for x in range(W):
            pix[x, y] = (6, 10, 22, a)
    return Image.alpha_composite(im.convert("RGBA"), overlay)


def gold_line(draw: ImageDraw.ImageDraw, y: int, width: int = 280, thickness: int = 3) -> None:
    x0 = (W - width) // 2
    draw.rectangle((x0, y, x0 + width, y + thickness), fill=GOLD)


def save(im: Image.Image, name: str) -> Path:
    path = CAMP / name
    im.convert("RGB").save(path, "PNG", optimize=True)
    print("wrote", path)
    return path


def title_card() -> None:
    base = cover(CAMP / "scene2-title-bg.jpg").convert("RGBA")
    veil = Image.new("RGBA", (W, H), (6, 14, 32, 70))
    base = Image.alpha_composite(base, veil)
    draw = ImageDraw.Draw(base)
    kicker = font(INTER_M, 28)
    kicker_text = "INTERNATIONAL FRIENDSHIP PAIRING"
    kx, ky = centered(draw, 210, kicker_text, kicker)
    draw.text((kx, ky), kicker_text, font=kicker, fill=GOLD)
    gold_line(draw, 268, 220, 2)
    title_font = font(CINZEL, 96)
    line1 = "PAIR GROUP"
    line2 = "WORLDWIDE"
    x1, y1 = centered(draw, 330, line1, title_font)
    x2, y2 = centered(draw, 450, line2, title_font)
    draw_gold_3d(draw, (x1, y1), line1, title_font, 14)
    draw_gold_3d(draw, (x2, y2), line2, title_font, 14)
    gold_line(draw, 590, 360, 3)
    sub = font(INTER_R, 32)
    tag = "Where strangers become friends"
    sx, sy = centered(draw, 620, tag, sub)
    draw.text((sx, sy), tag, font=sub, fill=MIST)
    save(base, "card-title.png")


def step_card(still: str, number: str, label: str, out: str, portrait: bool = False) -> None:
    base = shade_bottom(cover(CAMP / still), 0.58)
    draw = ImageDraw.Draw(base)
    badge_r = 46
    bx, by = 90, H - 170
    draw.ellipse((bx, by, bx + badge_r * 2, by + badge_r * 2), fill=GOLD)
    nf = font(INTER_B, 44)
    nw, nh = text_size(draw, number, nf)
    draw.text((bx + badge_r - nw / 2, by + badge_r - nh / 2 - 4), number, font=nf, fill=NAVY)
    lf = font(INTER_B, 42)
    draw.text((bx + badge_r * 2 + 28, by + 18), label, font=lf, fill=WHITE)
    kicker = font(INTER_M, 20)
    draw.text((bx + badge_r * 2 + 28, by + 72), "PAIR GROUP WORLDWIDE", font=kicker, fill=GOLD)
    if portrait:
        face = circle_portrait(CAMP / "member-portrait.jpg", 280)
        base.paste(face, (W - 360, 140), face)
    save(base, out)


def group_card() -> None:
    base = shade_bottom(cover(CAMP / "scene4-group.jpg"), 0.72)
    draw = ImageDraw.Draw(base)
    k = font(INTER_M, 22)
    t = "ONE WORLD  ·  DIFFERENT PEOPLE  ·  MEANINGFUL CONNECTIONS"
    tx, ty = centered(draw, H - 96, t, k)
    draw.text((tx, ty), t, font=k, fill=GOLD)
    save(base, "card-group.png")


def smiles_card() -> None:
    save(cover(CAMP / "scene1-smiles.jpg"), "card-smiles.png")


def globe_card() -> None:
    save(cover(CAMP / "scene1-globe-friends.jpg"), "card-globe.png")


def finale_card() -> None:
    base = cover(CAMP / "finale-bg.jpg").convert("RGBA")
    veil = Image.new("RGBA", (W, H), (6, 14, 32, 40))
    base = Image.alpha_composite(base, veil)
    draw = ImageDraw.Draw(base)
    kicker = font(INTER_M, 24)
    ktext = "PAIR GROUP WORLDWIDE"
    kx, ky = centered(draw, 250, ktext, kicker)
    draw.text((kx, ky), ktext, font=kicker, fill=GOLD)
    gold_line(draw, 300, 200, 2)
    title_font = font(CINZEL, 52)
    lines = ["ONE WORLD.", "DIFFERENT PEOPLE.", "MEANINGFUL CONNECTIONS."]
    y = 340
    for line in lines:
        x, _ = centered(draw, y, line, title_font)
        draw_gold_3d(draw, (x, y), line, title_font, 8)
        y += 78
    pill = "JOIN US TODAY!"
    pf = font(INTER_B, 28)
    pw, ph = text_size(draw, pill, pf)
    pad_x, pad_y = 46, 18
    px = (W - pw) // 2
    py = 700
    draw.rounded_rectangle(
        (px - pad_x, py - pad_y, px + pw + pad_x, py + ph + pad_y),
        radius=40,
        fill=GOLD,
    )
    draw.text((px, py - 2), pill, font=pf, fill=NAVY)
    save(base, "card-finale.png")


def main() -> None:
    CAMP.mkdir(parents=True, exist_ok=True)
    globe_card()
    smiles_card()
    title_card()
    step_card("scene3-upload.jpg", "1", "UPLOAD YOUR PICTURE", "card-step-upload.png", portrait=True)
    step_card("scene3-paired.jpg", "2", "GET PAIRED BY THE ADMIN", "card-step-paired.png")
    step_card("scene3-chat.jpg", "3", "CHAT AND MAKE FRIENDS", "card-step-chat.png")
    group_card()
    finale_card()


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
