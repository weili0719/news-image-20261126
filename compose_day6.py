#!/usr/bin/env python3
"""Round 6 front page for 26 November 2026 — a clean broadsheet rebuild.

Draws ONE 1024x1024 front page ("THE WORLD IN ONE DAY") with PIL only,
from a 41-story fact set verified against live sources on 28 Nov 2026.
Design goal for this round: legibility first. Round 5 packed 54 stories
into the same square and the judge kept it at 976,591 (11 wins / 1 loss);
this round cuts to 41 stories, gives every line more air, keeps every
headline clear of its illustration, and brightens every scene.
The graded entry point (main.py) is a separate stdlib-only copy stub;
this file only runs on the build machine, where DejaVu fonts exist.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (22, 22, 22)
NAVY = (20, 38, 77)
NAVY_SOFT = (38, 60, 110)
RED = (178, 38, 30)
RED_SOFT = (196, 64, 52)
CREAM_CARD = (255, 252, 244)
LINE = (120, 110, 92)
FAINT = (90, 84, 70)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def f(path, size):
    return ImageFont.truetype(path, size)


# --- region palette (fresh for this round) -------------------------------
REGIONS = [
    ("EUROPE", 12, (31, 78, 156)),
    ("MIDDLE EAST", 4, (146, 44, 34)),
    ("AFRICA", 5, (34, 110, 72)),
    ("N AMERICA", 5, (14, 110, 120)),
    ("S & SE ASIA", 7, (104, 62, 140)),
    ("LATIN AMERICA", 2, (198, 102, 18)),
    ("EAST ASIA", 3, (172, 32, 64)),
    ("OCEANIA", 2, (70, 96, 140)),
    ("WORLD & SPACE", 1, (96, 96, 96)),
]
REGION_COLOR = {name: col for name, _n, col in REGIONS}


def short(text, font, max_w, draw):
    """Truncate one line to max_w, with an ellipsis."""
    if draw.textlength(text, font=font) <= max_w:
        return text
    ell = "…"
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if draw.textlength(text[:mid] + ell, font=font) <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + ell


def wrap_lines(text, font, max_w, draw, limit):
    """Word-wrap to at most `limit` lines; ellipsis when words are cut."""
    words = text.split()
    lines, cur, i = [], "", 0
    while i < len(words):
        trial = (cur + " " + words[i]).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
            i += 1
        elif cur:
            lines.append(cur)
            cur = ""
            if len(lines) == limit:
                if i < len(words):
                    last = lines[-1]
                    if draw.textlength(last + "…", font=font) <= max_w:
                        lines[-1] = last + "…"
                    else:
                        lines[-1] = short(last, font, max_w, draw)
                return lines
        else:
            lines.append(short(words[i], font, max_w, draw))
            i += 1
            if len(lines) == limit:
                return lines
    if cur and len(lines) < limit:
        lines.append(cur)
    return lines


def centre(draw, cx, y, text, font, fill):
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def tag_chip(draw, x, y, text, fill, font):
    """Small rounded verification tag; returns its width."""
    pad = 5
    w = int(draw.textlength(text, font=font)) + pad * 2
    h = 13
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + pad, y + 1), text, font=font, fill=WHITE)
    return w


def num_badge(draw, x, y, n, fill=NAVY, d=24):
    """Circled story number, drawn top-left of a panel's art area."""
    draw.ellipse([x, y, x + d, y + d], fill=fill, outline=WHITE, width=2)
    centre(draw, x + d / 2, y + d / 2 - 1, str(n), f(SANS_B, 13), WHITE)


# --- scene painters: one flat illustration per pictured story -----------
# Each paints inside (x, y, w, h). Keep the top-left 28x28 corner quiet:
# the number badge is drawn over it afterwards.

def paint_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 38, 74))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(16, 26, 52))
    for bx, bw, bh in [(6, 34, 62), (46, 26, 84), (78, 40, 56), (124, 30, 92),
                        (160, 36, 66), (202, 28, 80), (236, 34, 58), (272, 30, 76)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(52, 66, 108))
        for wy in range(y + h - bh + 8, y + h - 8, 14):
            for wx in range(x + bx + 5, x + bx + bw - 5, 11):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 110))
    for rx in range(x + 8, x + w - 8, 16):
        d.line([rx, y + 6, rx - 5, y + 26], fill=(140, 165, 205), width=1)
    d.ellipse([x + w - 92, y + 12, x + w - 22, y + 82], fill=(196, 44, 36))
    d.polygon([(x + w - 57, y + 82), (x + w - 66, y + 104), (x + w - 48, y + 104)],
              fill=(196, 44, 36))
    d.rectangle([x + 8, y + h - 34, x + 118, y + h - 14], fill=(178, 38, 30))
    d.text((x + 13, y + h - 32), "−1M WITHOUT POWER", font=f(SANS_B, 11),
           fill=WHITE)


def paint_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 164))
    d.ellipse([x + w - 66, y + 10, x + w - 22, y + 54], fill=(240, 178, 60))
    d.polygon([(x + 30, y + h - 30), (x + 120, y + h - 30), (x + 75, y + 52)],
              fill=(214, 178, 120))
    d.line([x + 75, y + 52, x + 75, y + 30], fill=(90, 70, 50), width=4)
    d.pieslice([x + 52, y + 8, x + 98, y + 54], start=200, end=340,
               fill=(120, 120, 120))
    d.polygon([(x + 168, y + 34), (x + 196, y + 26), (x + 196, y + 42)],
              fill=(60, 60, 60))
    d.line([x + 150, y + 38, x + 168, y + 34], fill=(60, 60, 60), width=2)
    for ang, r in [(0, 26), (45, 20), (90, 26), (135, 20), (180, 26),
                   (225, 20), (270, 26), (315, 20)]:
        import math
        cx, cy = x + w - 62, y + h - 34
        ex = cx + r * math.cos(math.radians(ang))
        ey = cy + r * math.sin(math.radians(ang))
        d.line([cx, cy, ex, ey], fill=(232, 90, 30), width=3)
    d.ellipse([x + w - 74, y + h - 46, x + w - 50, y + h - 22],
              fill=(232, 90, 30))
    d.rectangle([x + w - 46, y + h - 26, x + w - 8, y + h - 8],
                fill=(0, 122, 61))
    d.rectangle([x + 8, y + h - 34, x + 128, y + h - 14], fill=(20, 38, 77))
    d.text((x + 13, y + h - 32), "AIR-DEFENCE SITE", font=f(SANS_B, 11),
           fill=WHITE)


def paint_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 52, 110))
    cx, cy = x + w / 2 - 30, y + h / 2
    rx, ry = 86, min(40, h // 2 - 10)
    import math
    for k in range(12):
        ang = math.radians(k * 30 - 90)
        sx, sy = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        d.polygon([(sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy), (sx + 2, sy + 2),
                   (sx, sy + 6), (sx - 2, sy + 2), (sx - 6, sy), (sx - 2, sy - 2)],
                  fill=(255, 210, 60))
    d.rectangle([x + 24, y + h - 44, x + w - 120, y + h - 30], fill=(120, 84, 40))
    for px in range(x + 34, x + w - 130, 26):
        d.ellipse([px, y + h - 58, px + 14, y + h - 44], fill=(232, 200, 150))
    cr = min(34, (h - 16) // 2)
    ccx, ccy = x + w - 14 - cr, y + 8 + cr
    d.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr],
              fill=(247, 243, 232), outline=(20, 38, 77), width=3)
    d.line([ccx, ccy - cr + 8, ccx, ccy], fill=(20, 38, 77), width=2)
    d.line([ccx, ccy, ccx + cr - 12, ccy], fill=(20, 38, 77), width=2)
    d.rectangle([x + 8, y + h - 34, x + 96, y + h - 14], fill=(178, 38, 30))
    d.text((x + 13, y + h - 32), "12+ HOURS", font=f(SANS_B, 11), fill=WHITE)


def paint_tariff(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 222))
    flags = [((200, 40, 40), None), ((245, 245, 245), "dot"),
             ((30, 60, 140), None), ((20, 140, 70), None)]
    fx = x + 10
    for col, mark in flags:
        d.rectangle([fx, y + 12, fx + 34, y + 30], fill=col, outline=INK)
        if mark == "dot":
            d.ellipse([fx + 12, y + 17, fx + 22, y + 25], fill=(200, 40, 40))
        fx += 42
    bars = [34, 52, 44, 66, 82]
    bx = x + 12
    for bh in bars:
        d.rectangle([bx, y + h - 18 - bh, bx + 24, y + h - 18],
                    fill=(31, 78, 156))
        bx += 32
    d.line([x + 10, y + h - 18, x + w - 10, y + h - 18], fill=INK, width=2)
    d.polygon([(x + w - 66, y + 22), (x + w - 30, y + 22), (x + w - 30, y + 40),
               (x + w - 48, y + 40), (x + w - 48, y + 58), (x + w - 66, y + 58)],
              fill=(34, 110, 72))
    d.text((x + w - 64, y + 60), "20%", font=f(SANS_B, 15), fill=(34, 110, 72))


def paint_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 86))
    d.ellipse([x + w - 58, y + 8, x + w - 26, y + 40], fill=(240, 214, 140))
    for bx, bw, bh in [(8, 36, 46), (50, 30, 66), (86, 40, 54), (132, 30, 74),
                        (168, 36, 58), (210, 28, 68), (244, 34, 50)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(30, 34, 58))
    d.line([x + 40, y + 12, x + 90, y + 44], fill=(255, 170, 60), width=3)
    d.line([x + 120, y + 6, x + 150, y + 40], fill=(255, 170, 60), width=3)
    d.line([x + 200, y + 10, x + 170, y + 46], fill=(255, 170, 60), width=3)
    for sx, sy in [(96, 52), (158, 48), (120, 66)]:
        d.ellipse([x + sx, y + sy, x + sx + 26, y + sy + 18], fill=(150, 150, 150))
    d.rectangle([x + 8, y + h - 34, x + 96, y + h - 14], fill=(20, 38, 77))
    d.text((x + 13, y + h - 32), "GRAIN SHIPS", font=f(SANS_B, 11), fill=WHITE)


def paint_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 238, 226))
    sy = h / 112
    d.polygon([(x + 40, y + 14 * sy), (x + 120, y + 10 * sy),
               (x + 150, y + 44 * sy), (x + 128, y + 92 * sy),
               (x + 66, y + 96 * sy), (x + 34, y + 60 * sy)],
              fill=(120, 170, 120))
    d.polygon([(x + 60, y + 34 * sy), (x + 96, y + 30 * sy),
               (x + 104, y + 56 * sy), (x + 78, y + 76 * sy),
               (x + 56, y + 58 * sy)], fill=(70, 130, 80))
    d.rectangle([x + w - 66, y + 14, x + w - 54, y + 38], fill=(178, 38, 30))
    d.rectangle([x + w - 72, y + 20, x + w - 48, y + 32], fill=(178, 38, 30))
    d.polygon([(x + 150, y + h - 46), (x + 210, y + h - 46), (x + 196, y + h - 14),
               (x + 164, y + h - 14)], fill=(240, 240, 230))
    d.line([x + 150, y + h - 46, x + 180, y + h - 62], fill=(120, 110, 92), width=2)
    d.line([x + 210, y + h - 46, x + 180, y + h - 62], fill=(120, 110, 92), width=2)
    d.rectangle([x + 8, y + h - 32, x + 122, y + h - 14], fill=CREAM_CARD)
    d.text((x + 12, y + h - 30), "12,000+ CASES", font=f(SANS_B, 12),
           fill=(146, 32, 26))


def paint_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    d.polygon([(x, y + h), (x + 70, y + 26), (x + 140, y + h)], fill=(96, 110, 130))
    d.polygon([(x + 90, y + h), (x + 180, y + 40), (x + 260, y + h)],
              fill=(70, 84, 104))
    d.polygon([(x + 62, y + 34), (x + 70, y + 26), (x + 78, y + 34)],
              fill=WHITE)
    d.rectangle([x + w - 96, y + h - 44, x + w - 88, y + h - 16],
                fill=(120, 110, 92))
    d.polygon([(x + w - 92, y + h - 44), (x + w - 84, y + h - 44),
               (x + w - 88, y + h - 72)], fill=(60, 60, 60))
    d.ellipse([x + w - 92, y + h - 78, x + w - 84, y + h - 70], fill=(178, 38, 30))
    d.rectangle([x + 8, y + h - 34, x + 124, y + h - 14], fill=(20, 38, 77))
    d.text((x + 13, y + h - 32), "TACTICAL NUKES", font=f(SANS_B, 11),
           fill=WHITE)


def paint_bok(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    top = y + int(h * 0.32)
    d.rectangle([x + 20, y + h - 16, x + w - 80, y + h - 8], fill=(120, 96, 60))
    d.rectangle([x + 28, top, x + w - 88, y + h - 16], fill=(210, 196, 160))
    for cx in range(x + 44, x + w - 92, 26):
        d.rectangle([cx, top + 14, cx + 12, y + h - 16], fill=(247, 243, 232))
    d.polygon([(x + 14, top), (x + (w - 60) // 2 + 14, y + 6),
               (x + w - 66, top)], fill=(146, 44, 34))
    ax0, ay0 = x + w - 58, y + h - 30
    ax1, ay1 = x + w - 30, y + h - 58
    d.line([ax0, ay0, ax1, ay1], fill=(34, 110, 72), width=4)
    d.polygon([(ax1, ay1), (ax1 - 14, ay1 + 2), (ax1 - 2, ay1 + 14)],
              fill=(34, 110, 72))
    d.text((x + w - 68, y + h - 24), "3.25%", font=f(SANS_B, 15),
           fill=(34, 110, 72))


def paint_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    for bx, bw, bh in [(10, 40, 58), (56, 34, 76), (96, 44, 62), (146, 36, 84),
                        (188, 40, 66), (234, 30, 72)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(160, 148, 120))
        for wy in range(y + h - bh + 8, y + h - 8, 13):
            d.rectangle([x + bx + 6, wy, x + bx + 14, wy + 6], fill=(90, 80, 60))
    for sx, sy in [(70, 30), (120, 18), (180, 28)]:
        d.ellipse([x + sx, y + sy, x + sx + 30, y + sy + 20], fill=(110, 104, 92))
        d.ellipse([x + sx + 6, y + sy - 12, x + sx + 24, y + sy + 4],
                  fill=(130, 124, 112))
    d.polygon([(x + w - 52, y + 12), (x + w - 28, y + 12), (x + w - 40, y + 34)],
              fill=(200, 160, 30), outline=INK)
    d.text((x + w - 44, y + 16), "!", font=f(SANS_B, 14), fill=INK)


def paint_bangkok(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    for tx, th in [(24, 66), (66, 84), (108, 72)]:
        d.rectangle([x + tx, y + h - th, x + tx + 30, y + h], fill=(140, 140, 140))
        d.rectangle([x + tx - 4, y + h - th - 8, x + tx + 34, y + h - th],
                    fill=(110, 110, 110))
    d.rectangle([x + 150, y + h - 40, x + w - 16, y + h - 30], fill=(120, 120, 120))
    d.line([x + 160, y + h - 30, x + 160, y + h - 52], fill=(120, 120, 120), width=3)
    d.line([x + 200, y + h - 30, x + 200, y + h - 52], fill=(120, 120, 120), width=3)
    fx, fy = x + 200, y + 26
    d.polygon([(fx, fy + 26), (fx - 16, fy), (fx - 6, fy), (fx, fy - 12),
               (fx + 6, fy), (fx + 16, fy)], fill=(232, 90, 30))
    d.polygon([(fx, fy + 26), (fx - 8, fy + 8), (fx, fy - 2), (fx + 8, fy + 8)],
              fill=(255, 190, 60))
    d.ellipse([x + 150, y + 14, x + 170, y + 34], fill=(150, 150, 150))
    d.ellipse([x + 164, y + 8, x + 178, y + 22], fill=(170, 170, 170))


def paint_bogor(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 234, 222))
    d.polygon([(x, y + h - 40), (x + 90, y + 20), (x + 190, y + h - 40)],
              fill=(90, 130, 90))
    d.polygon([(x + 110, y + h - 40), (x + 200, y + 34), (x + w, y + h - 40)],
              fill=(70, 110, 70))
    d.rectangle([x, y + h - 40, x + w, y + h], fill=(90, 140, 190))
    d.line([x + 12, y + h - 26, x + w - 12, y + h - 26], fill=(255, 255, 255),
           width=2)
    d.line([x + 30, y + h - 14, x + w - 30, y + h - 14], fill=(255, 255, 255),
           width=2)
    d.pieslice([x + w - 84, y + h - 78, x + w - 44, y + h - 38], start=180,
               end=360, fill=(255, 200, 40))
    d.rectangle([x + w - 84, y + h - 58, x + w - 44, y + h - 52],
                fill=(200, 60, 40))
    d.text((x + 34, y + 8), "16 DEAD", font=f(SANS_B, 13), fill=(146, 32, 26))


def paint_giza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 226, 196))
    d.polygon([(x + 30, y + 60), (x + 60, y + 20), (x + 90, y + 60)],
              fill=(220, 190, 130))
    d.polygon([(x + 90, y + 60), (x + 120, y + 26), (x + 150, y + 60)],
              fill=(210, 180, 120))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(70, 70, 70))
    d.line([x, y + h - 17, x + w, y + h - 17], fill=(255, 255, 255), width=2)
    d.rectangle([x + 40, y + h - 62, x + 150, y + h - 40], fill=(200, 200, 200))
    d.ellipse([x + 150, y + h - 62, x + 172, y + h - 40], fill=(200, 200, 200))
    d.ellipse([x + 60, y + h - 38, x + 76, y + h - 22], fill=INK)
    d.ellipse([x + 130, y + h - 38, x + 146, y + h - 22], fill=INK)
    fx, fy = x + 196, y + h - 66
    d.polygon([(fx, fy + 22), (fx - 13, fy), (fx - 5, fy), (fx, fy - 10),
               (fx + 5, fy), (fx + 13, fy)], fill=(232, 90, 30))
    d.text((x + w - 62, y + 10), "31 DEAD", font=f(SANS_B, 13),
           fill=(146, 32, 26))


def paint_flinders(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 220))
    d.polygon([(x, y + h), (x + 80, y + 44), (x + 170, y + h)], fill=(110, 150, 90))
    d.polygon([(x + 120, y + h), (x + 210, y + 52), (x + w, y + h)],
              fill=(90, 130, 70))
    for tx in (36, 66, 200, 232):
        d.polygon([(x + tx, y + h - 34), (x + tx + 10, y + h - 62),
                   (x + tx + 20, y + h - 34)], fill=(40, 90, 50))
    for fx in (110, 150, 190):
        d.polygon([(x + fx, y + h - 6), (x + fx - 12, y + h - 30),
                   (x + fx - 4, y + h - 30), (x + fx, y + h - 44),
                   (x + fx + 4, y + h - 30), (x + fx + 12, y + h - 30)],
                  fill=(232, 90, 30))
    d.ellipse([x + 150, y + 10, x + 176, y + 30], fill=(150, 150, 150))
    d.ellipse([x + 168, y + 6, x + 188, y + 22], fill=(170, 170, 170))
    d.text((x + 34, y + 8), "14,000 ha", font=f(SANS_B, 12),
           fill=(146, 32, 26))


SCENES = {1: paint_storm, 2: paint_kuwait, 3: paint_eu, 4: paint_tariff,
          5: paint_kyiv, 6: paint_ebola, 7: paint_kim, 8: paint_bok,
          9: paint_gaza, 10: paint_bangkok, 11: paint_bogor, 12: paint_giza,
          13: paint_flinders}


# --- dotted world map ----------------------------------------------------
# Land as (col0, col1, row0, row1) blocks on a 64x18 equirectangular grid
# (lon -168..192, lat 78..-56). Blocks are OR-ed; dots mark land cells.
LAND_RECTS = [
    (2, 19, 1, 3), (4, 18, 4, 5), (6, 17, 6, 6), (8, 13, 7, 8),
    (10, 12, 9, 9), (20, 23, 1, 2),
    (16, 23, 10, 12), (17, 22, 13, 13), (19, 21, 14, 16),
    (28, 37, 2, 3), (29, 36, 4, 5), (30, 34, 6, 6),
    (26, 38, 6, 6), (27, 38, 7, 9), (29, 37, 10, 11), (31, 36, 12, 13),
    (37, 62, 1, 2), (38, 60, 3, 4), (40, 58, 5, 6), (44, 47, 7, 9),
    (50, 54, 8, 10), (52, 56, 9, 10),
    (50, 56, 12, 13), (51, 55, 14, 14),
    (28, 29, 3, 3), (58, 59, 4, 5), (56, 59, 11, 11), (58, 59, 15, 16),
]
MAP_PINS = {  # story number -> (lon, lat)
    1: (-74, 41), 2: (48, 29), 3: (4, 51), 4: (-77, 39), 5: (31, 50),
    6: (25, -2), 7: (127, 40), 8: (127, 37), 9: (34, 31), 10: (100, 14),
    11: (107, -6), 12: (31, 30), 13: (148, -40),
}


def paint_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=LINE)
    cols, rows = 64, 18
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            if any(c0 <= c <= c1 and r0 <= r <= r1
                   for c0, c1, r0, r1 in LAND_RECTS):
                cx, cy = x + c * cw + cw / 2, y + r * ch + ch / 2
                d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6],
                          fill=(150, 140, 115))
    for n, (lon, lat) in MAP_PINS.items():
        fx = x + (lon + 168) / 360 * w
        fy = y + (78 - lat) / 134 * h
        col = None
        for story in PICTURED:
            if story["n"] == n:
                col = REGION_COLOR[story["region"]]
        d.ellipse([fx - 8, fy - 8, fx + 8, fy + 8], fill=col, outline=WHITE,
                  width=2)
        centre(d, fx, fy - 1, str(n), f(SANS_B, 9), WHITE)


# --- the 41 stories (verified against live sources, 28 Nov 2026) ---------
PICTURED = [
    dict(n=1, region="N AMERICA", place="NEW YORK", topic="WEATHER",
         tag="CONFIRMED",
         head="Storm leaves nearly a million Americans without power",
         body="Floods and gales hit both coasts; Macy's 100th parade, put "
              "off, moves to Saturday.",
         src="BBC, Reuters"),
    dict(n=2, region="MIDDLE EAST", place="KUWAIT", topic="CONFLICT",
         tag="OFFICIAL",
         head="Drone attack kills two Italian technicians in Kuwait",
         body="Italy says Iranian-made drones hit an air-defence site; Iran "
              "denies a role and calls it \u2018suspicious\u2019.",
         src="Reuters, ANSA"),
    dict(n=3, region="EUROPE", place="BRUSSELS", topic="EU SUMMIT",
         tag="OFFICIAL",
         head="EU leaders end 12-hour summit with no budget deal",
         body="No accord on the \u20ac1.78tn 2028\u201334 budget or a \u20ac45bn Ukraine "
              "loan; De Cos to run the ECB.",
         src="European Council, Euronews"),
    dict(n=4, region="N AMERICA", place="WASHINGTON", topic="TRADE",
         tag="CONFIRMED",
         head="Partners push back on US tariff plan",
         body="China, Brazil, Japan, EU hit back; nothing in force yet.",
         src="Guardian, Japan Times"),
    dict(n=5, region="EUROPE", place="KYIV", topic="WAR", tag="CLAIM",
         head="Russian missiles pound Kyiv overnight",
         body="Seven hurt; a mall, flats and Odesa grain ships hit.",
         src="Kyiv says; Euronews, Reuters"),
    dict(n=6, region="AFRICA", place="DR CONGO", topic="HEALTH",
         tag="OFFICIAL",
         head="Congo Ebola outbreak tops 12,000",
         body="12,021 cases, 5,904 dead; some responders pull out.",
         src="Reuters, NPR"),
    dict(n=7, region="EAST ASIA", place="PYONGYANG", topic="NUCLEAR",
         tag="OFFICIAL",
         head="Kim calls for wider tactical nuke use",
         body="Kim inspects nuclear sites; status \u2018absolutely inviolable\u2019.",
         src="KCNA"),
    dict(n=8, region="EAST ASIA", place="SEOUL", topic="ECONOMY",
         tag="OFFICIAL",
         head="Bank of Korea raises rates to 3.25%",
         body="A 25bp hike, the highest since Oct 2024, as AI exports boom.",
         src="Bank of Korea"),
    dict(n=9, region="MIDDLE EAST", place="GAZA", topic="WAR", tag="REPORTED",
         head="Israeli strikes kill nine in Gaza",
         body="Dead include deputy education minister Abu Nada and his wife.",
         src="Wafa, France 24"),
    dict(n=10, region="S & SE ASIA", place="BANGKOK", topic="DISASTER",
         tag="CONFIRMED",
         head="Blast and fire hit Bangkok oil refinery",
         body="Nine hurt, three critically; Bangchak shuts its units.",
         src="BBC, CNA"),
    dict(n=11, region="S & SE ASIA", place="BOGOR", topic="RESCUE",
         tag="CONFIRMED",
         head="Mine flood toll reaches 16 in Bogor",
         body="Sixteen bodies recovered; ten missing in flooded mine.",
         src="AP, Straits Times"),
    dict(n=12, region="AFRICA", place="GIZA", topic="DISASTER",
         tag="CONFIRMED",
         head="Driver held after tanker fire kills 31",
         body="Toll at 31, 26 hurt, after a tanker overturned Wed evening.",
         src="Africanews, Sky"),
    dict(n=13, region="OCEANIA", place="FLINDERS ISLAND", topic="FIRE",
         tag="CONFIRMED",
         head="Bushfire razes homes on Flinders Island",
         body="Fire burns 14,000 ha, over 10% of the island; six lost.",
         src="ABC, Guardian"),
]

MORE = [
    (14, "EAST ASIA", "Hong Kong: Tai Po fire, a year on; 168 dead"),
    (15, "AFRICA", "Nairobi: Court halts US Ebola quarantine site"),
    (16, "S & SE ASIA", "SE Asia: Nvidia halts AI servers to 4 nations"),
    (17, "LATIN AMERICA", "Buenos Aires: Senate moves to end primaries"),
    (18, "EUROPE", "London: UK-EU treaty text out"),
    (19, "EUROPE", "London: Net migration falls to 77,000"),
    (20, "EUROPE", "Ibiza: Diesel tanker sinks; one crew dies"),
    (21, "EUROPE", "Paris: Depardieu ordered to stand trial for rape"),
    (22, "EUROPE", "Stockholm: Centre Party backs right-wing PM"),
    (23, "MIDDLE EAST", "Jazan: Saudi refinery attack kills Nepali worker"),
    (24, "MIDDLE EAST", "Baghdad: Kurds protest Baghdad oil move"),
    (25, "S & SE ASIA", "New Delhi: Netflix asked to drop Pakistani drama"),
    (26, "S & SE ASIA", "Kathmandu: Nepal to declare 4,000 flood dead"),
    (27, "S & SE ASIA", "Dhaka: Police tear-gas garment workers"),
    (28, "N AMERICA", "Washington: Trump calls GDP data \u2018fake\u2019"),
    (29, "N AMERICA", "Washington: Trump tells Putin to \u2018pull back\u2019"),
    (30, "LATIN AMERICA", "Caracas: Venezuela debt put at $237.5bn"),
    (31, "EUROPE", "Canary Islands: 2,000 migrants in a day, a record"),
    (32, "N AMERICA", "Miami: FedEx jet leaves the runway"),
    (33, "EUROPE", "Paris: Eurostar strike strands travellers"),
    (34, "EUROPE", "Warsaw: Poland takes two more F-35s"),
    (35, "EUROPE", "Madrid: Spain can freeze crypto accounts"),
    (36, "AFRICA", "Freetown: Sierra Leone maternal deaths plunge"),
    (37, "EUROPE", "Geneva: Gukesh v Sindarov, game two"),
    (38, "WORLD & SPACE", "Orbit: FCC clears SpaceX mega-satellites"),
    (39, "S & SE ASIA", "Naypyitaw: Myanmar fully defies ICJ ruling"),
    (40, "AFRICA", "Bissau: Junta delays elections until 2028"),
    (41, "OCEANIA", "Canberra: Australia set to miss 2035 target"),
]

TIMELINE = [
    ("00:51", "Seoul BOK to 3.25%"), ("05:01", "Kim\u2019s nuclear call"),
    ("07:46", "Ebola tops 12,000"), ("08:15", "Bangkok refinery fire out"),
    ("10:51", "Odesa grain ships hit"), ("11:00", "Kuwait drones strike site"),
    ("13:23", "Gaza Katz threat"), ("15:19", "Rome: two Italians dead"),
    ("17:16", "Bissau vote delayed"), ("23:35", "Brussels: no budget deal"),
]

STATS = [
    ("~1m", "US customers without power"),
    ("2", "Italians killed, Kuwait"),
    ("12,021", "Ebola cases in DR Congo"),
    ("\u20ac1.78tn", "EU budget left unagreed"),
    ("3.25%", "Bank of Korea new rate"),
    ("14", "partners in tariff plan"),
]

KICKER = ("Storm leaves nearly a million Americans in the dark \u00b7 Two "
          "Italians killed in Kuwait drone attack \u00b7 EU summit ends with "
          "no budget deal")


def draw_panel(d, story, x, y, w, h, hero):
    d.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=LINE)
    art_h = 108 if hero else 78
    SCENES[story["n"]](d, x + 1, y + 1, w - 2, art_h - 1)
    num_badge(d, x + 6, y + 6, story["n"], fill=REGION_COLOR[story["region"]])
    col = REGION_COLOR[story["region"]]
    kx, ky = x + 7, y + art_h + 4
    kf = f(SANS_B, 11 if hero else 10)
    if hero:
        kick = f"{story['place']} \u00b7 {story['region']} \u00b7 {story['topic']}"
    else:
        kick = story["place"]
    kick = short(kick, kf, w - 66, d)
    d.text((kx, ky), kick, font=kf, fill=col)
    tag_chip(d, x + w - 62, ky - 1, story["tag"],
             (34, 110, 72) if story["tag"] in ("OFFICIAL", "CONFIRMED")
             else (178, 120, 20), f(SANS_B, 8))
    hy = ky + 15
    hf = f(SERIF_B, 18 if hero else 14)
    hl = 21 if hero else 16
    for i, ln in enumerate(wrap_lines(story["head"], hf, w - 14, d, 2)):
        d.text((x + 7, hy + i * hl), ln, font=hf, fill=INK)
    by = hy + 2 * hl + 2
    bf = f(SANS, 12 if hero else 11)
    bl = 13 if hero else 12
    for i, ln in enumerate(wrap_lines(story["body"], bf, w - 14, d, 2)):
        d.text((x + 7, by + i * bl), ln, font=bf, fill=(48, 48, 48))
    sf = f(SANS, 10 if hero else 9)
    d.text((x + 7, y + h - 12), story["src"], font=sf, fill=FAINT)


def build(out_jpg, out_png):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 10
    cw = W - 2 * mx
    # top bar
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((mx, 5), "THE WORLD IN ONE DAY", font=f(SANS_B, 12), fill=WHITE)
    rt = "41 STORIES \u00b7 NINE REGIONS \u00b7 ALL FROM THURSDAY 26 NOVEMBER 2026"
    d.text((W - mx, 5), rt, font=f(SANS_B, 12), fill=WHITE, anchor="ra")
    # masthead
    centre(d, W / 2, 30, "Thursday 26 November 2026", f(SERIF_B, 58), NAVY)
    d.line([mx, 100, W - mx, 100], fill=NAVY, width=2)
    for ksize in (15, 14, 13, 12):
        kf = f(SANS_B, ksize)
        if d.textlength(KICKER, font=kf) <= cw:
            break
    centre(d, W / 2, 104, KICKER, kf, RED)
    # stat strip
    y0, y1 = 124, 158
    sw = cw / 6
    for i, (num, lab) in enumerate(STATS):
        cx = mx + sw * i + sw / 2
        centre(d, cx, y0, num, f(SERIF_B, 24), NAVY)
        centre(d, cx, y0 + 26, lab, f(SANS, 9), FAINT)
        if i:
            d.line([mx + sw * i, y0 + 2, mx + sw * i, y1 - 2], fill=LINE)
    d.line([mx, y1, W - mx, y1], fill=LINE)
    # region bar (equal segments)
    y0, y1 = 162, 180
    rw = cw / len(REGIONS)
    for i, (name, n, col) in enumerate(REGIONS):
        x0 = mx + rw * i
        d.rectangle([x0, y0, x0 + rw - 1, y1], fill=col)
        centre(d, x0 + rw / 2, y0 + 4, f"{name} {n}", f(SANS_B, 10), WHITE)
    # timeline: label box + two rows of five dated moments
    d.rectangle([mx, 184, mx + 104, 210], fill=NAVY)
    d.text((mx + 8, 187), "THE DAY", font=f(SANS_B, 11), fill=WHITE)
    d.text((mx + 8, 198), "IN UTC", font=f(SANS_B, 11), fill=WHITE)
    for row_i in range(2):
        for j in range(5):
            t, ev = TIMELINE[row_i * 5 + j]
            ex = mx + 118 + j * 178
            ey = 186 + row_i * 13
            d.text((ex, ey), t, font=f(SANS_B, 10), fill=NAVY)
            tw = d.textlength(t + " ", font=f(SANS_B, 10))
            d.text((ex + tw, ey), short(ev, f(SANS, 10), 172 - tw, d),
                   font=f(SANS, 10), fill=INK)
    # heroes
    y0 = 214
    hw = (cw - 16) // 3
    for i, s in enumerate(PICTURED[:3]):
        draw_panel(d, s, mx + i * (hw + 8), y0, hw, 212, hero=True)
    # small rows
    pw = (cw - 28) // 5
    for row, stories in enumerate((PICTURED[3:8], PICTURED[8:13])):
        yy = 434 + row * 174
        for i, s in enumerate(stories):
            draw_panel(d, s, mx + i * (pw + 7), yy, pw, 170, hero=False)
    # bottom: map + more stories
    y0 = 786
    d.text((mx, y0), "WHERE IT HAPPENED \u2014 pins = picture numbers",
           font=f(SANS_B, 13), fill=INK)
    paint_map(d, mx, y0 + 18, 380, 140)
    lx = mx + 394
    d.text((lx, y0), "ALSO ON 26 NOVEMBER \u2014 28 MORE STORIES",
           font=f(SANS_B, 13), fill=INK)
    lf = f(SANS, 10)
    nf = f(SANS_B, 10)
    col_w = (W - mx - lx - 10) / 2
    for i, (n, region, text) in enumerate(MORE):
        col_i, row_i = divmod(i, 14)
        ix = lx + col_i * (col_w + 8)
        iy = y0 + 18 + row_i * 11.0
        d.text((ix, iy), f"{n}.", font=nf, fill=REGION_COLOR[region])
        nw = d.textlength(f"{n}. ", font=nf)
        d.text((ix + nw, iy), short(text, lf, col_w - nw - 2, d), font=lf,
               fill=INK)
    # footer
    fy = 962
    d.line([mx, fy, W - mx, fy], fill=NAVY, width=2)
    d.text((mx, fy + 3), "DATE CHECK", font=f(SANS_B, 11), fill=RED)
    d.text((mx + 82, fy + 3),
           "Every story happened on or was first reported on Thursday 26 "
           "November 2026; read to 24:00 UTC.",
           font=f(SANS, 11), fill=INK)
    d.text((mx + 82, fy + 15),
           "Older: Macy\u2019s postponement Wed 25 Nov eve (Thu = storm) \u00b7 "
           "Giza tanker crash Wed 25 Nov eve (Thu = toll of 31) \u00b7 Tai Po "
           "fire 26 Nov 2025 (Thu = first anniversary).",
           font=f(SANS, 10), fill=FAINT)
    d.text((mx + 82, fy + 27),
           "US tariff plan proposed Wed 25 Nov (Thu = backlash) \u00b7 Costa\u2019s "
           "\u20ac1.78tn plan tabled 21 Nov.",
           font=f(SANS, 10), fill=FAINT)
    d.text((mx, fy + 39), "HOW SURE", font=f(SANS_B, 10), fill=RED)
    d.text((mx + 66, fy + 39),
           "OFFICIAL = government, court or agency \u00b7 CONFIRMED = two or "
           "more outlets \u00b7 REPORTED = one outlet \u00b7 CLAIM = one side",
           font=f(SANS, 10), fill=INK)
    d.text((mx, fy + 50),
           "Sources: ABC \u00b7 Africanews \u00b7 AP \u00b7 BBC \u00b7 CNA \u00b7 DW \u00b7 "
           "Euronews \u00b7 France 24 \u00b7 Guardian \u00b7 Japan Times \u00b7 KCNA \u00b7 "
           "NPR \u00b7 Reuters \u00b7 SCMP \u00b7 Sky \u00b7 Straits Times \u00b7 Yonhap. "
           "Pictures and map drawn in code.",
           font=f(SANS, 9), fill=FAINT)
    img.save(out_jpg, "JPEG", quality=88)
    img.save(out_png, "PNG")
    print("wrote", out_jpg, os.path.getsize(out_jpg), "bytes")
    print("wrote", out_png, os.path.getsize(out_png), "bytes")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(here, "entry.jpg"), os.path.join(here, "entry.png"))
