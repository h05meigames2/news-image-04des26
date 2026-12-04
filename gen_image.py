#!/usr/bin/env python3
"""Draw the 1024x1024 front page for news-image-20261204 (make.fun).

Sums up the world's news of Friday 4 December 2026 as one newspaper front
page. Pillow only, no network, fully deterministic: the same input always
produces the same PNG bytes. Run: python3 gen_image.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (163, 22, 33)
NAVY = (27, 42, 74)
GOLD = (201, 162, 39)
GREY = (107, 107, 96)
LIGHT = (233, 227, 211)
DARK_SKY = (24, 32, 54)
ORANGE = (214, 110, 44)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, fill, max_w, leading=None):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.28)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def kicker(draw, x, y, text, color=RED):
    f = font(F_SANS_B, 17)
    draw.text((x, y), text, font=f, fill=color)
    draw.line([(x, y + 26), (x + 200, y + 26)], fill=color, width=2)
    return y + 34


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_kyiv(img, x0, y0, x1, y1):
    """Dusk skyline of Kyiv with a strike glow and smoke columns. Box ~150 px.

    Drawn on its own layer first so smoke and glow clip cleanly at the box.
    """
    w, h = x1 - x0, y1 - y0
    scene = Image.new("RGB", (w, h), DARK_SKY)
    d = ImageDraw.Draw(scene)
    # horizon glow
    for i in range(40):
        a = 1 - i / 40
        col = (int(24 + (214 - 24) * a * 0.55), int(32 + (110 - 32) * a * 0.55),
               int(54 + (44 - 54) * a * 0.55))
        d.line([(0, h - 62 + i), (w, h - 62 + i)], fill=col)
    # stars
    for sx, sy in [(40, 12), (120, 26), (210, 10), (300, 22), (390, 14),
                   (470, 28), (560, 12), (640, 24), (720, 14), (820, 26),
                   (900, 12), (960, 22)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(220, 220, 200))
    # buildings
    base = h - 30
    heights = [62, 80, 54, 88, 70, 50, 84, 60, 76, 46, 68, 56]
    bx = 0
    bw = w // len(heights)
    for hh in heights:
        d.rectangle([bx + 4, base - hh, bx + bw - 4, base], fill=(12, 16, 30))
        for wy in range(base - hh + 10, base - 8, 18):
            for wx in range(bx + 10, bx + bw - 10, 18):
                if (wx * 7 + wy * 13) % 5 < 2:
                    d.rectangle([wx, wy, wx + 5, wy + 6], fill=(240, 200, 90))
        bx += bw
    # strike glow + smoke over the centre building
    cx = w // 2
    gy = base - 88
    for r in (34, 26, 17, 9):
        col = (230, 90 + r // 2, 30) if r > 17 else (250, 200, 90)
        d.ellipse([cx - r, gy - r // 2, cx + r, gy + r // 2], fill=col)
    for k, (ox, oy, s) in enumerate([(0, 0, 26), (14, -22, 32), (-12, -44, 36),
                                     (6, -64, 38), (-4, -82, 32)]):
        d.ellipse([cx + ox - s // 2, gy - 6 + oy - s // 2,
                   cx + ox + s // 2, gy - 6 + oy + s // 2],
                  fill=(96, 96, 92) if k % 2 == 0 else (120, 118, 110))
    # street
    d.rectangle([0, base, w, h], fill=(38, 36, 34))
    d.line([(0, base + 12), (w, base + 12)], fill=(200, 170, 60), width=2)
    # caption
    d.rectangle([0, h - 24, w, h], fill=(0, 0, 0))
    d.text((10, h - 21),
           "KYIV — A Russian strike on a shopping mall kills four, after days of attacks on the capital.",
           font=font(F_SANS, 13), fill=(235, 235, 225))
    img.paste(scene, (x0, y0))


def draw_capitol(draw, x0, y0, x1, y1):
    """US Capitol dome above a microchip. Box is short (~96 px)."""
    draw.rectangle([x0, y0, x1, y1], fill=LIGHT)
    mid = (x0 + x1) // 2
    base = y1 - 4
    # dome (upper half of an ellipse)
    draw.pieslice([mid - 52, y0 + 2, mid + 52, y0 + 58], 180, 360, fill=NAVY)
    draw.rectangle([mid - 52, y0 + 30, mid + 52, base - 26], fill=NAVY)
    draw.rectangle([mid - 72, base - 26, mid + 72, base - 16], fill=NAVY)
    for i in range(7):
        cx = mid - 63 + i * 18
        draw.rectangle([cx, base - 16, cx + 10, base], fill=(250, 250, 245))
    draw.rectangle([mid - 2, y0, mid + 2, y0 + 8], fill=GOLD)
    # chip, right side
    cx0, cy0, cs = x1 - 104, y0 + 6, 84
    draw.rounded_rectangle([cx0, cy0, cx0 + cs, cy0 + cs], radius=8,
                           fill=(30, 30, 34))
    draw.rounded_rectangle([cx0 + 21, cy0 + 21, cx0 + 63, cy0 + 63], radius=4,
                           fill=(70, 130, 180))
    for p in range(4):
        off = 16 + p * 18
        draw.line([(cx0 + off, cy0 - 8), (cx0 + off, cy0)], fill=(120, 120, 120), width=4)
        draw.line([(cx0 + off, cy0 + cs), (cx0 + off, cy0 + cs + 8)], fill=(120, 120, 120), width=4)
        draw.line([(cx0 - 8, cy0 + off), (cx0, cy0 + off)], fill=(120, 120, 120), width=4)
        draw.line([(cx0 + cs, cy0 + off), (cx0 + cs + 8, cy0 + off)], fill=(120, 120, 120), width=4)


def draw_medal(draw, x0, y0, x1, y1):
    """A Nobel-style medal with ribbon, stamped with a crack. Box ~96 px."""
    draw.rectangle([x0, y0, x1, y1], fill=LIGHT)
    cx, cy, r = (x0 + x1) // 2, y0 + 58, 32
    # ribbon
    draw.polygon([(cx - 34, y0 + 2), (cx - 4, y0 + 2), (cx - 16, cy - r + 2),
                  (cx - 40, cy - r + 2)], fill=RED)
    draw.polygon([(cx + 4, y0 + 2), (cx + 34, y0 + 2), (cx + 40, cy - r + 2),
                  (cx + 16, cy - r + 2)], fill=(120, 16, 26))
    # medal
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    draw.ellipse([cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12],
                 outline=(150, 115, 20), width=2)
    draw.text((cx - 13, cy - 16), "N", font=font(F_SERIF_B, 30), fill=(90, 66, 10))
    # crack
    draw.line([(cx + 18, cy - r), (cx + 5, cy - 8), (cx + 20, cy + 10),
               (cx + 4, cy + r - 4)], fill=(90, 66, 10), width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # top red rule
    d.rectangle([0, 0, W, 10], fill=RED)
    # masthead
    d.text((W // 2, 20), "THE WORLD", font=font(F_SERIF_B, 88),
           fill=INK, anchor="ma")
    d.text((W // 2, 112), "IN ONE DAY",
           font=font(F_SANS_B, 26), fill=RED, anchor="ma")
    d.text((W // 2, 146), "FRIDAY, 4 DECEMBER 2026  •  THE PICTURE OF THE DAY'S NEWS",
           font=font(F_SANS, 19), fill=INK, anchor="ma")
    rule(d, 24, 180, 1000, width=3)
    rule(d, 24, 186, 1000, width=1)

    # ---- lead story: Kyiv ----
    y = kicker(d, 24, 196, "UKRAINE WAR  —  KYIV UNDER FIRE")
    y = para(d, 24, y, "Russian strike hits Kyiv mall — four killed",
             font(F_SERIF_B, 40), INK, 976, leading=48)
    y = para(d, 24, y + 4,
             "Mayor Vitali Klitschko says the mall strike follows two days of heavy "
             "attacks on the capital that killed and injured dozens.",
             font(F_SERIF, 20), INK, 976, leading=26)
    draw_kyiv(img, 24, y + 6, 1000, y + 6 + 150)

    # ---- second row: Huang / Nobel ----
    y2 = y + 6 + 150 + 12
    rule(d, 24, y2, 1000, width=2)
    y2 += 12
    # left: Nvidia
    yl = kicker(d, 24, y2, "CHIPS & POWER")
    yl = para(d, 24, yl, "Senators grill Nvidia chief Huang",
              font(F_SERIF_B, 26), INK, 460, leading=32)
    yl = para(d, 24, yl + 4,
              "Both parties tear into Jensen Huang over Nvidia AI chips “smuggled” into "
              "China — a national-security risk, senators say. Nvidia has lost a quarter "
              "of its value in a month.",
              font(F_SERIF, 18), INK, 460, leading=22)
    draw_capitol(d, 24, yl + 6, 488, yl + 6 + 96)
    yl = yl + 6 + 96
    # right: Nobel
    yr = kicker(d, 512, y2, "NOBEL ROW")
    yr = para(d, 512, yr, "Trump: Nobel ouster proves prize “politically controlled”",
              font(F_SERIF_B, 26), INK, 488, leading=32)
    yr = para(d, 512, yr + 4,
              "Norway's ruling Labour Party denies the Nobel Peace Prize committee leader "
              "a new term. Trump says the decision explains why he has not won it.",
              font(F_SERIF, 18), INK, 488, leading=22)
    draw_medal(d, 512, yr + 6, 1000, yr + 6 + 96)
    yr = yr + 6 + 96
    y3 = max(yl, yr) + 12
    rule(d, 24, y3, 1000, width=2)

    # ---- briefs row ----
    y = y3 + 12
    briefs = [
        ("FREED", "Russia frees US teacher Stephen Hubbard, 74, as envoy Witkoff lands "
                  "for Ukraine talks in St Petersburg."),
        ("DEAL DEAD", "The Trump–Putin diesel tanker sails away after three weeks off the "
                      "US coast without selling a single drop."),
        ("INDIA", "Parliament passes women's reservation and delimitation bills; "
                  "House adjourned sine die."),
    ]
    x = 24
    for tag, text in briefs:
        d.text((x, y), tag, font=font(F_SANS_B, 16), fill=RED)
        para(d, x, y + 24, text, font(F_SERIF, 16), INK, 300, leading=20)
        x += 324
    y += 24 + 20 * 3 + 8
    rule(d, 24, y, 1000, width=2)

    # ---- ticker ----
    y += 10
    d.text((24, y), "ALSO TODAY", font=font(F_SANS_B, 15), fill=RED)
    y = para(d, 24, y + 22,
             "UN seeks $2.8bn to fight famine in Africa  •  Nepal flood toll rises to 5,366  •  "
             "Strongest El Niño on record to peak in Dec–Jan  •  Gukesh draws Game 7 in Geneva  •  "
             "AI “proves” the Riemann hypothesis — the $1m prize is in question",
             font(F_SERIF, 15), INK, 976, leading=20)
    # footer
    d.text((24, H - 22), "make.fun — the picture of Friday's news",
           font=font(F_SANS, 13), fill=GREY)
    d.text((1000, H - 22), "50 top entries share $100",
           font=font(F_SANS, 13), fill=GREY, anchor="ra")

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    raise SystemExit(main())
