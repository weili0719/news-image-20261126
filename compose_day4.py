#!/usr/bin/env python3
"""Round 4 front page: Thursday 26 November 2026, 54 stories, 9 regions.

Code-drawn 1024x1024 newspaper front page (PIL only, no network, no clock,
no randomness). Run: python3 main.py  -> writes /output/entry.png and
./entry.png (identical bytes on every run).
Facts verified fresh on 27 Nov 2026 via Reuters, AP, Al Jazeera, Yonhap,
SCMP, Euronews, DW, BOK, KCNA, USTR, PowerOutage.us and others; every
carry-over from an earlier day is flagged in the DATE CHECK footer.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 14
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

PAPER = (247, 243, 232)
INK = (17, 17, 17)
NAVY = (20, 38, 77)
NAVY2 = (28, 52, 102)
RED = (178, 35, 27)
GOLD = (217, 164, 65)
CREAM = (250, 246, 236)
GREY = (110, 108, 100)
LINE = (60, 58, 50)

REGION_COLORS = {
    "EUROPE": (47, 91, 179),
    "MIDDLE EAST": (179, 84, 30),
    "AFRICA": (122, 92, 0),
    "N AMERICA": (31, 122, 92),
    "S & SE ASIA": (122, 63, 160),
    "LATIN AMERICA": (176, 48, 96),
    "EAST ASIA": (192, 57, 43),
    "OCEANIA": (14, 124, 134),
    "WORLD & SPACE": (85, 85, 85),
}

TAG_COLORS = {
    "OFFICIAL": (27, 94, 32),
    "CONFIRMED": (21, 80, 140),
    "REPORTED": (146, 94, 0),
    "CLAIM": (178, 35, 27),
}


def load_font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF = lambda s: load_font("DejaVuSerif-Bold.ttf", s)
F_SANS = lambda s: load_font("DejaVuSans.ttf", s)
F_BOLD = lambda s: load_font("DejaVuSans-Bold.ttf", s)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap_to(draw, text, font, max_w):
    """Greedy wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_block(draw, text, font, max_w, max_lines, min_size=8):
    """Wrap text; shrink font until it fits max_lines. Returns (font, lines)."""
    size = font.size
    while size > min_size:
        lines = wrap_to(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return font, lines
        size -= 1
        font = load_font(font.path, size) if hasattr(font, "path") else font
        # DejaVu fonts loaded via truetype keep .path; rebuild by family name
        font = rebuild(font, size)
    return font, wrap_to(draw, text, font, max_w)[:max_lines]


def rebuild(font, size):
    # PIL keeps the file path on the font object; fall back to family guess.
    path = getattr(font, "path", None) or os.path.join(FONT_DIR, "DejaVuSans.ttf")
    return ImageFont.truetype(path, size)


def shrink_to(draw, text, font, max_w, min_size=8):
    while text_w(draw, text, font) > max_w and font.size > min_size:
        font = rebuild(font, font.size - 1)
    return font


def tag_chip(draw, x, y, tag):
    """Verification tag chip; returns width used."""
    font = F_BOLD(9)
    pad = 5
    tw = text_w(draw, tag, font)
    w = int(tw) + 2 * pad
    bg = TAG_COLORS[tag]
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=bg)
    draw.text((x + pad, y + 2), tag, font=font, fill=(255, 255, 255))
    return w


def tag_chip_right(draw, right_x, y, tag):
    """Verification tag chip whose right edge is at right_x."""
    font = F_BOLD(9)
    w = int(text_w(draw, tag, font)) + 10
    x = right_x - w
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3,
                           fill=TAG_COLORS[tag])
    draw.text((x + 5, y + 2), tag, font=font, fill=(255, 255, 255))
    return w


def num_badge(draw, x, y, n, d=20):
    draw.ellipse([x, y, x + d, y + d], fill=RED, outline=(255, 255, 255), width=1)
    font = F_BOLD(11)
    s = str(n)
    draw.text((x + d / 2 - text_w(draw, s, font) / 2, y + 4), s,
              font=font, fill=(255, 255, 255))


def rule(draw, x, y, w, color=INK, width=1):
    draw.line([x, y, x + w, y], fill=color, width=width)


# ---------------------------------------------------------------- data
# Pictured stories: 3 heroes + 10 small panels.
HEROES = [
    dict(n=1, place="NEW YORK", region="N AMERICA", topic="WEATHER",
         title="Storm leaves nearly a million Americans without power",
         body="Peak outages hit 961,000; Central Park logs its wettest "
              "Thanksgiving, 1.82 in. Macy's 100th parade moves to Sat 28 Nov.",
         tag="CONFIRMED", src="PowerOutage.us · AP · NPR",
         scene="storm", lon=-74, lat=41),
    dict(n=2, place="KUWAIT", region="MIDDLE EAST", topic="CONFLICT",
         title="Drone attack kills two Italian technicians in Kuwait",
         body="Iranian-made drones hit a Skyguard air-defence site; two "
              "Rheinmetall Italia men die from debris. Kuwait blames Iran; "
              "Tehran denies it.",
         tag="CONFIRMED", src="Reuters · Al Jazeera · ANSA",
         scene="kuwait", lon=48, lat=29),
    dict(n=3, place="BRUSSELS", region="EUROPE", topic="EU SUMMIT",
         title="EU leaders end 12-hour summit with no budget deal",
         body="Costa's €1.78tn compromise fails; leaders pick Spain's De Cos "
              "to run the ECB from Feb 2027. Next try: 17 Dec.",
         tag="OFFICIAL", src="European Council · Euronews · DW",
         scene="europe", lon=4, lat=51),
]

SMALL = [
    dict(n=4, place="WASHINGTON", region="N AMERICA", topic="TRADE",
         title="Partners push back on US tariff plan",
         body="China, Brazil, Japan, EU hit back at the 25 Nov plan; "
              "nothing in force yet.",
         tag="CONFIRMED", src="USTR · SCMP · Reuters",
         scene="tariffs", lon=-77, lat=39),
    dict(n=5, place="KYIV", region="EUROPE", topic="WAR",
         title="Russia's missiles pound Kyiv overnight",
         body="Seven hurt as missiles hit a mall and flats; grain ship hit "
              "off Odesa.",
         tag="CONFIRMED", src="Klitschko · Reuters · AP",
         scene="kyiv", lon=30, lat=50),
    dict(n=6, place="DR CONGO", region="AFRICA", topic="HEALTH",
         title="Congo Ebola cases pass 12,000",
         body="12,021 cases, 5,904 dead; fighting in Ituri forces response "
              "teams out.",
         tag="OFFICIAL", src="DRC Health Ministry · AP",
         scene="ebola", lon=23, lat=-3),
    dict(n=7, place="PYONGYANG", region="EAST ASIA", topic="NUCLEAR",
         title="Kim calls for wider tactical nuke use",
         body="Kim inspects nuclear sites; the North's status is 'absolutely "
              "inviolable'.",
         tag="OFFICIAL", src="KCNA · Reuters",
         scene="pyongyang", lon=126, lat=39),
    dict(n=8, place="SEOUL", region="EAST ASIA", topic="ECONOMY",
         title="Bank of Korea raises rates to 3.25%",
         body="A 25bp hike, the highest since Oct 2024, as AI exports boom.",
         tag="OFFICIAL", src="BOK · Yonhap",
         scene="seoul", lon=127, lat=38),
    dict(n=9, place="GAZA", region="MIDDLE EAST", topic="WAR",
         title="Israeli strikes kill nine in Gaza",
         body="Dead include deputy education minister Abu Nada and his wife.",
         tag="REPORTED", src="Medics · The Hindu · Al Jazeera",
         scene="gaza", lon=34, lat=31),
    dict(n=10, place="BANGKOK", region="S & SE ASIA", topic="DISASTER",
         title="Refinery blast hurts nine in Bangkok",
         body="Blast at Bangchak's Phra Khanong plant; nine hurt, three "
              "critical.",
         tag="CONFIRMED", src="Bangchak · AP · Dawn",
         scene="bangkok", lon=100, lat=14),
    dict(n=11, place="BOGOR", region="S & SE ASIA", topic="RESCUE",
         title="Mine flood toll reaches 16 in Bogor",
         body="Sixteen bodies recovered from a flooded illegal gold mine; ten "
              "missing.",
         tag="CONFIRMED", src="BASARNAS · AP",
         scene="bogor", lon=107, lat=-6),
    dict(n=12, place="GIZA", region="AFRICA", topic="DISASTER",
         title="Egypt detains driver after tanker fire kills 31",
         body="Toll confirmed at 31, 26 hurt, after a tanker overturned on "
              "Wed evening.",
         tag="CONFIRMED", src="AP · Al Jazeera",
         scene="giza", lon=31, lat=30),
    dict(n=13, place="FLINDERS ISLAND", region="OCEANIA", topic="WILDFIRE",
         title="Bushfire razes homes on Flinders Island",
         body="Fire burns 14,000 ha, over 10% of the island; six structures "
              "lost.",
         tag="CONFIRMED", src="Tasmania Fire Service · ABC",
         scene="flinders", lon=148, lat=-40),
]

# "Also on 26 November": city, one line, region.
MORE = [
    ("Hong Kong", "Tai Po fire victims mourned a year on; 168 died", "EAST ASIA"),
    ("Nairobi", "Court halts US-backed Ebola quarantine site", "AFRICA"),
    ("SE Asia", "Nvidia halts AI server shipments to four nations", "S & SE ASIA"),
    ("Buenos Aires", "Senate moves to suspend primaries, aiding Milei", "LATIN AMERICA"),
    ("London", "UK-EU treaty text out, with a 10-year clause", "EUROPE"),
    ("London", "Net migration falls to 77,000", "EUROPE"),
    ("Ibiza", "Diesel tanker sinks; one crew member dies", "EUROPE"),
    ("Paris", "Depardieu to stand trial for rape", "EUROPE"),
    ("Stockholm", "Centre backs right-wing PM", "EUROPE"),
    ("Jazan", "Attack on Saudi refinery kills one", "MIDDLE EAST"),
    ("Baghdad", "Kurds protest Baghdad oil move", "MIDDLE EAST"),
    ("Jerusalem", "Eight Frenchmen jailed for life over IS", "MIDDLE EAST"),
    ("Doha", "Thousands of Kurds protest", "MIDDLE EAST"),
    ("Bissau", "Junta delays elections to 2028", "AFRICA"),
    ("Nairobi", "Cult leader convicted of terror charges", "AFRICA"),
    ("Conakry", "Guinea orders clean-up of rubbish-choked capital", "AFRICA"),
    ("Edo", "Gunmen free 46 abducted schoolgirls", "AFRICA"),
    ("Mumbai", "India marks 18 years since the 26/11 attacks", "S & SE ASIA"),
    ("New Delhi", "India asks Netflix to drop a drama", "S & SE ASIA"),
    ("Kathmandu", "Nepal to declare 2,000 flood missing dead", "S & SE ASIA"),
    ("Dhaka", "Police tear-gas garment workers", "S & SE ASIA"),
    ("Melbourne", "Sinner out of Australian Open after surgery", "OCEANIA"),
    ("Washington", "Trump urges Putin to 'pull back' in Europe", "N AMERICA"),
    ("Washington", "Trump calls GDP data 'fake'", "N AMERICA"),
    ("Mexico City", "Mexico seeks US talks on SpaceX airspace", "N AMERICA"),
    ("Caracas", "Venezuela puts its debt at $237.5bn", "LATIN AMERICA"),
    ("Canary Islands", "About 2,000 migrants arrive in a day, a record", "EUROPE"),
    ("Miami", "FedEx jet leaves the runway", "N AMERICA"),
    ("California", "King tides batter coast; 9m waves", "N AMERICA"),
    ("Paris", "Eurostar strike strands travellers", "EUROPE"),
    ("Warsaw", "Poland takes two more F-35s", "EUROPE"),
    ("Belgrade", "Serbia sets date for presidential election", "EUROPE"),
    ("Madrid", "Spain can freeze crypto accounts without court order", "EUROPE"),
    ("Freetown", "Sierra Leone maternal deaths plunge", "AFRICA"),
    ("Cape Town", "Court ends apartheid-era case", "AFRICA"),
    ("Brasilia", "Brazil hits back at Washington's tariff plan", "LATIN AMERICA"),
    ("Canberra", "Australia may miss 2035 emissions target", "OCEANIA"),
    ("Geneva", "FIDE title match: Gukesh v Sindarov, game two", "EUROPE"),
    ("Orbit", "FCC clears SpaceX's million-satellite data centres", "WORLD & SPACE"),
    ("Naypyitaw", "Myanmar fully defies ICJ ruling", "S & SE ASIA"),
    ("Khartoum", "Families return to homes left by war", "AFRICA"),
]

STATS = [
    ("~1m", "US customers without power"),
    ("2", "Italians killed in Kuwait"),
    ("12,021", "Ebola cases in DR Congo"),
    ("€1.78tn", "EU budget compromise"),
    ("3.25%", "Bank of Korea's new rate"),
    ("14", "partners in US tariff plan"),
]

TIMELINE = [
    ("00:51", "Seoul: BOK lifts rate to 3.25%"),
    ("05:01", "Pyongyang: Kim's nuclear call"),
    ("07:46", "Bunia: Ebola tops 12,000"),
    ("08:15", "Bangkok: refinery fire out"),
    ("10:51", "Odesa: grain ship hit"),
    ("11:00", "Kuwait: drones strike air-defence site"),
    ("13:23", "Gaza: Katz threat"),
    ("15:19", "Rome: two Italians dead"),
    ("17:16", "Bissau: vote delayed"),
    ("23:35", "Brussels: no budget deal"),
]

ALL_STORIES = HEROES + SMALL
TOTAL = len(ALL_STORIES) + len(MORE)


# ---------------------------------------------------------------- scenes
def night_sky(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([x0, y0 + i, x1, y0 + i], fill=c)


def lit_windows(draw, bx, by, bw, bh, cols, rows, lit=(255, 214, 130)):
    """Grid of windows, most lit, a few dark, on a building rect."""
    if cols < 1 or rows < 1:
        return
    cw, ch = bw / cols, bh / rows
    for r in range(rows):
        for c in range(cols):
            if (r * 7 + c * 3) % 9 == 0:
                continue
            x = bx + c * cw + 1
            y = by + r * ch + 1
            draw.rectangle([x, y, x + max(1, cw - 3), y + max(1, ch - 3)],
                           fill=lit)


def rain_lines(draw, box, color=(170, 200, 230), step=14):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, step):
        draw.line([x, y0 + 4, x - 6, y0 + 18], fill=color, width=1)
        draw.line([x + 5, y0 + 26, x - 1, y0 + 40], fill=color, width=1)


def scene_storm(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (16, 24, 54), (52, 74, 118))
    # moon glow
    draw.ellipse([x1 - 52, y0 + 8, x1 - 22, y0 + 38], fill=(232, 226, 190))
    # skyline: tall tower centre, blocks left and right
    bw, bh = x1 - x0, y1 - y0
    towers = [(6, 34, 52, 0.52), (64, 26, 46, 0.66), (118, 40, 58, 0.44),
              (182, 30, 44, 0.60), (232, 44, 52, 0.38), (288, 36, 34, 0.50)]
    for dx, dw, dh, frac in towers:
        tx = x0 + dx
        th = int(bh * frac)
        draw.rectangle([tx, y1 - th, tx + dw, y1 - 14], fill=(10, 14, 30))
        lit_windows(draw, tx + 3, y1 - th + 4, dw - 6, th - 10, 4, 6)
        # rooftop antenna / beacon
        draw.line([tx + dw // 2, y1 - th, tx + dw // 2, y1 - th - 8],
                  fill=(200, 60, 50), width=2)
    # big red Macy's balloon, clear of the number badge (badge sits top-left)
    draw.ellipse([x0 + 34, y0 + 12, x0 + 92, y0 + 66], fill=(198, 32, 28))
    draw.ellipse([x0 + 48, y0 + 22, x0 + 70, y0 + 42], fill=(226, 90, 80))
    # leaning utility pole + sagging wires
    px = x0 + 236
    draw.line([px, y1 - 14, px + 14, y1 - 88], fill=(8, 8, 10), width=4)
    draw.line([px + 14, y1 - 88, px + 34, y1 - 84], fill=(8, 8, 10), width=3)
    draw.arc([px - 40, y1 - 92, px + 60, y1 - 40], 200, 340, fill=(20, 20, 24), width=2)
    draw.arc([px - 10, y1 - 96, px + 90, y1 - 44], 200, 340, fill=(20, 20, 24), width=2)
    # wet street with reflections
    draw.rectangle([x0, y1 - 14, x1, y1], fill=(24, 34, 58))
    for rx in range(x0 + 10, x1 - 8, 26):
        draw.line([rx, y1 - 8, rx + 12, y1 - 8], fill=(255, 214, 130), width=2)
    rain_lines(draw, box)
    # caption chip
    chip(draw, x0 + 8, y1 - 34, "~1M WITHOUT POWER", (255, 255, 255), RED)


def scene_kuwait(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (96, 52, 26), (214, 138, 62))
    # sun low on horizon
    draw.ellipse([x1 - 70, y0 + 26, x1 - 34, y0 + 62], fill=(240, 190, 90))
    # desert ground
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(120, 84, 44))
    draw.rectangle([x0, y1 - 26, x1, y1 - 22], fill=(150, 108, 60))
    # radar dish on mast, left
    mx, my = x0 + 52, y1 - 26
    draw.line([mx, my, mx, my - 52], fill=(40, 40, 44), width=4)
    draw.arc([mx - 26, my - 78, mx + 26, my - 30], 180, 360, fill=(230, 230, 225), width=3)
    draw.line([mx - 24, my - 54, mx + 24, my - 54], fill=(230, 230, 225), width=2)
    # second antenna mast
    ax = x0 + 108
    draw.line([ax, y1 - 26, ax, y1 - 70], fill=(40, 40, 44), width=3)
    for k in range(3):
        draw.line([ax - 10 + k * 10, y1 - 66 + k * 6, ax + 10 - k * 10, y1 - 66 + k * 6],
                  fill=(200, 60, 50), width=2)
    # low building / bunker
    draw.rectangle([x0 + 140, y1 - 52, x0 + 210, y1 - 26], fill=(70, 60, 48))
    lit_windows(draw, x0 + 146, y1 - 48, 58, 20, 5, 2)
    # drone silhouette, upper right
    dx, dy = x0 + 236, y0 + 34
    draw.ellipse([dx - 16, dy - 5, dx + 16, dy + 5], fill=(20, 20, 22))
    draw.line([dx - 24, dy - 8, dx + 24, dy - 8], fill=(20, 20, 22), width=2)
    draw.line([dx - 24, dy + 8, dx + 24, dy + 8], fill=(20, 20, 22), width=2)
    draw.ellipse([dx - 28, dy - 12, dx - 18, dy - 4], fill=(90, 90, 95))
    draw.ellipse([dx + 18, dy - 12, dx + 28, dy - 4], fill=(90, 90, 95))
    # explosion burst over the bunker
    ex, ey = x0 + 176, y1 - 66
    for ang, ln in [(0, 26), (45, 20), (90, 28), (135, 20), (180, 26),
                    (225, 20), (270, 28), (315, 20)]:
        import math
        rx = ex + ln * math.cos(math.radians(ang))
        ry = ey + ln * math.sin(math.radians(ang))
        draw.line([ex, ey, rx, ry], fill=(255, 170, 40), width=3)
    draw.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(255, 210, 90))
    draw.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 240, 180))
    # smoke puffs
    for sx, sy, r in [(ex - 26, ey - 22, 9), (ex + 20, ey - 30, 11), (ex + 34, ey - 14, 8)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(90, 80, 74))
    # Kuwait flag on a pole, right edge
    fx = x1 - 26
    draw.line([fx, y1 - 26, fx, y1 - 66], fill=(40, 40, 44), width=2)
    for i, col in enumerate([(0, 122, 94), (255, 255, 255), (206, 17, 38)]):
        draw.rectangle([fx, y1 - 66 + i * 6, fx + 20, y1 - 60 + i * 6], fill=col)
    chip(draw, x0 + 108, y0 + 8, "AIR-DEFENCE SITE", (255, 255, 255), (20, 38, 77))


def scene_europe(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (14, 30, 66), (38, 66, 128))
    # big EU oval of stars, centre-left
    cx, cy = x0 + 118, y0 + 58
    draw.ellipse([cx - 92, cy - 44, cx + 92, cy + 44], fill=(24, 48, 110),
                 outline=(217, 164, 65), width=2)
    import math
    for k in range(12):
        ang = math.radians(k * 30 - 90)
        sx = cx + 72 * math.cos(ang)
        sy = cy + 32 * math.sin(ang)
        draw.regular_polygon((sx, sy, 5), 5, fill=(255, 210, 63))
    # clock face, right: midnight, no deal
    ccx, ccy, cr = x1 - 58, y0 + 56, 40
    draw.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=(250, 246, 236),
                 outline=(17, 17, 17), width=3)
    for k in range(12):
        ang = math.radians(k * 30)
        x1t = ccx + (cr - 4) * math.sin(ang)
        y1t = ccy - (cr - 4) * math.cos(ang)
        x2t = ccx + (cr - 9) * math.sin(ang)
        y2t = ccy - (cr - 9) * math.cos(ang)
        draw.line([x1t, y1t, x2t, y2t], fill=(17, 17, 17), width=2)
    # hands at 12:00 (midnight) + one minute past
    draw.line([ccx, ccy, ccx, ccy - cr + 12], fill=(17, 17, 17), width=3)
    draw.line([ccx, ccy, ccx + 4, ccy - cr + 16], fill=(178, 35, 27), width=3)
    draw.ellipse([ccx - 4, ccy - 4, ccx + 4, ccy + 4], fill=(178, 35, 27))
    # summit table + chairs along the bottom
    draw.rectangle([x0 + 16, y1 - 34, x1 - 16, y1 - 22], fill=(60, 40, 24))
    for tx in range(x0 + 30, x1 - 30, 34):
        draw.rectangle([tx, y1 - 52, tx + 16, y1 - 34], fill=(90, 90, 100))
        draw.ellipse([tx + 2, y1 - 62, tx + 14, y1 - 50], fill=(210, 180, 140))
    # small flags on the table
    for i, col in enumerate([(0, 85, 164), (206, 17, 38), (255, 205, 0),
                             (0, 122, 94), (200, 60, 50)]):
        fx = x0 + 40 + i * 52
        draw.line([fx, y1 - 34, fx, y1 - 52], fill=(230, 230, 230), width=1)
        draw.rectangle([fx, y1 - 52, fx + 16, y1 - 44], fill=col)
    chip(draw, x0 + 140, y0 + 6, "12+ HOURS", (255, 255, 255), (20, 38, 77))
    chip(draw, x1 - 78, y1 - 30, "NO DEAL", (255, 255, 255), RED)


def chip(draw, x, y, text, fg, bg):
    font = F_BOLD(9)
    tw = int(text_w(draw, text, font))
    w = tw + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=bg)
    draw.text((x + 5, y + 2), text, font=font, fill=fg)
    return w


# ------------------------------------------------------- small scenes
def scene_tariffs(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 226, 208))
    draw.rectangle([x0, y0, x1, y0 + 16], fill=NAVY)
    draw.text((x0 + 28, y0 + 3), "14 PARTNERS", font=F_BOLD(9), fill=(255, 255, 255))
    bars = [("CHINA", 20, (192, 57, 43)), ("INDIA", 25, (230, 126, 34)),
            ("EU", 15, (47, 91, 179)), ("JAPAN", 15, (217, 164, 65))]
    bw = (x1 - x0 - 20) // 4
    base = y1 - 8
    for i, (lab, val, col) in enumerate(bars):
        bx = x0 + 10 + i * bw
        bh = int(val * 0.6)
        draw.rectangle([bx, base - bh, bx + bw - 8, base], fill=col)
        f = F_BOLD(9)
        draw.text((bx + 2, base - bh - 12), f"{val}%", font=f, fill=INK)
        f2 = F_BOLD(7)
        draw.text((bx, base + 1), lab, font=f2, fill=GREY)


def scene_kyiv(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (12, 16, 40), (60, 52, 80))
    # missile trails
    for sx, sy, ex, ey in [(x0 + 20, y0 + 8, x0 + 70, y0 + 34),
                           (x0 + 90, y0 + 4, x0 + 130, y0 + 30),
                           (x0 + 150, y0 + 10, x0 + 176, y0 + 28)]:
        draw.line([sx, sy, ex, ey], fill=(255, 170, 60), width=2)
        draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 210, 120))
    # buildings + fire
    for bx, bw, bh in [(8, 40, 22), (56, 34, 30), (98, 44, 18), (150, 36, 26)]:
        draw.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(8, 10, 22))
        lit_windows(draw, x0 + bx + 3, y1 - bh + 3, bw - 6, bh - 6, 3, 3)
    fx, fy = x0 + 110, y1 - 18
    draw.polygon([(fx, fy - 12), (fx - 8, fy + 4), (fx + 8, fy + 4)], fill=(255, 120, 30))
    draw.polygon([(fx, fy - 7), (fx - 5, fy + 4), (fx + 5, fy + 4)], fill=(255, 200, 80))
    draw.ellipse([x0 + 140, y1 - 26, x0 + 156, y1 - 10], fill=(120, 110, 104))


def scene_ebola(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 226, 210))
    draw.rectangle([x0, y1 - 18, x1, y1], fill=(120, 150, 110))
    # clinic tent
    tx, ty = x0 + 30, y1 - 18
    draw.polygon([(tx, ty - 30), (tx - 34, ty), (tx + 34, ty)], fill=(250, 246, 236))
    draw.polygon([(tx, ty - 30), (tx - 34, ty), (tx + 34, ty)], outline=(120, 40, 30), width=2)
    draw.rectangle([tx - 8, ty - 16, tx + 8, ty], fill=(120, 40, 30))
    # red cross sign, top right
    draw.rectangle([x0 + 140, y0 + 8, x0 + 166, y0 + 34], fill=(255, 255, 255))
    draw.rectangle([x0 + 150, y0 + 12, x0 + 156, y0 + 30], fill=(200, 30, 30))
    draw.rectangle([x0 + 144, y0 + 18, x0 + 162, y0 + 24], fill=(200, 30, 30))
    # virus dots drifting low, right of the tent
    for vx, vy, r in [(118, 42, 5), (134, 46, 4), (106, 48, 4), (126, 36, 3)]:
        draw.ellipse([x0 + vx - r, y0 + vy - r, x0 + vx + r, y0 + vy + r],
                     fill=(140, 40, 40))
    # responder figure with mask, clear of the cross sign
    draw.ellipse([x0 + 116, y1 - 44, x0 + 126, y1 - 34], fill=(240, 200, 160))
    draw.rectangle([x0 + 114, y1 - 34, x0 + 128, y1 - 18], fill=(240, 240, 240))


def scene_pyongyang(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (20, 20, 44), (70, 50, 90))
    draw.regular_polygon((x0 + 24, y0 + 12, 6), 5, fill=(255, 210, 63))
    # launcher + missile
    draw.rectangle([x0 + 20, y1 - 22, x0 + 150, y1 - 12], fill=(40, 44, 50))
    for wx in range(x0 + 28, x0 + 146, 18):
        draw.ellipse([wx, y1 - 10, wx + 8, y1 - 2], fill=(15, 15, 18))
    mx, my = x0 + 88, y1 - 22
    draw.polygon([(mx - 7, my), (mx - 7, my - 26), (mx, my - 36), (mx + 7, my - 26),
                  (mx + 7, my)], fill=(200, 200, 205))
    draw.polygon([(mx - 7, my - 26), (mx, my - 36), (mx + 7, my - 26)],
                 fill=(200, 60, 50))
    draw.rectangle([mx - 9, my - 8, mx + 9, my - 2], fill=(255, 210, 63))
    # warhead rows (Hwasan-31 style mini warheads)
    for i in range(4):
        wx = x0 + 158 + i * 9
        draw.polygon([(wx, y1 - 30), (wx + 4, y1 - 38), (wx + 8, y1 - 30)],
                     fill=(220, 220, 220))
        draw.rectangle([wx, y1 - 30, wx + 8, y1 - 18], fill=(180, 180, 185))


def scene_seoul(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(226, 234, 240))
    # bank building with columns
    draw.rectangle([x0 + 14, y0 + 14, x0 + 86, y1 - 6], fill=(70, 90, 120))
    draw.polygon([(x0 + 10, y0 + 14), (x0 + 50, y0 + 2), (x0 + 90, y0 + 14)],
                 fill=(50, 66, 92))
    for cx in range(x0 + 20, x0 + 82, 14):
        draw.rectangle([cx, y0 + 22, cx + 7, y1 - 14], fill=(220, 226, 232))
    # rising chart + big rate
    pts = [(x0 + 104, y1 - 16), (x0 + 126, y1 - 30), (x0 + 148, y1 - 26),
           (x0 + 170, y1 - 44)]
    draw.line(pts, fill=(27, 94, 32), width=3)
    draw.polygon([(x0 + 170, y1 - 44), (x0 + 162, y1 - 38), (x0 + 170, y1 - 34)],
                 fill=(27, 94, 32))
    f = F_BOLD(15)
    draw.text((x0 + 104, y0 + 4), "3.25%", font=f, fill=(27, 94, 32))
    chip(draw, x0 + 104, y0 + 26, "+25bp", (255, 255, 255), (27, 94, 32))


def scene_gaza(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (40, 32, 30), (120, 90, 70))
    # skyline
    for bx, bw, bh in [(6, 34, 24), (46, 28, 34), (80, 40, 20), (126, 30, 28),
                       (162, 26, 18)]:
        draw.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(16, 14, 18))
        lit_windows(draw, x0 + bx + 3, y1 - bh + 3, bw - 6, bh - 6, 3, 3,
                    lit=(255, 190, 110))
    # smoke columns + flash
    for sx in [x0 + 60, x0 + 140]:
        draw.ellipse([sx - 8, y0 + 12, sx + 8, y0 + 28], fill=(110, 100, 92))
        draw.ellipse([sx - 5, y0 + 2, sx + 5, y0 + 14], fill=(140, 130, 120))
    fx, fy = x0 + 96, y1 - 20
    draw.ellipse([fx - 14, fy - 10, fx + 14, fy + 10], fill=(255, 190, 80))
    draw.ellipse([fx - 7, fy - 5, fx + 7, fy + 5], fill=(255, 240, 180))


def scene_bangkok(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 226, 200))
    draw.rectangle([x0, y1 - 12, x1, y1], fill=(150, 140, 120))
    # refinery towers
    for tx, tw, th in [(14, 22, 34), (42, 18, 44), (66, 26, 28)]:
        draw.rectangle([x0 + tx, y1 - 12 - th, x0 + tx + tw, y1 - 12],
                       fill=(90, 96, 104))
        draw.line([x0 + tx + tw // 2, y1 - 12 - th, x0 + tx + tw // 2,
                   y1 - 22 - th], fill=(70, 74, 80), width=2)
    # distillation column with flame
    fx, fy = x0 + 118, y1 - 12
    draw.rectangle([fx, fy - 40, fx + 18, fy], fill=(120, 110, 100))
    draw.polygon([(fx + 2, fy - 40), (fx + 9, fy - 56), (fx + 16, fy - 40)],
                 fill=(255, 120, 30))
    draw.polygon([(fx + 5, fy - 40), (fx + 9, fy - 50), (fx + 13, fy - 40)],
                 fill=(255, 200, 80))
    # smoke + evacuation figures
    draw.ellipse([x0 + 150, y0 + 8, x0 + 172, y0 + 26], fill=(90, 86, 80))
    draw.ellipse([x0 + 164, y0 + 2, x0 + 182, y0 + 16], fill=(110, 106, 100))
    for px in [x0 + 150, x0 + 164]:
        draw.ellipse([px, y1 - 24, px + 7, y1 - 17], fill=(240, 200, 160))
        draw.rectangle([px - 1, y1 - 17, px + 8, y1 - 12], fill=(200, 60, 50))


def scene_bogor(draw, box):
    x0, y0, x1, y1 = box
    night_sky(draw, box, (24, 44, 34), (80, 110, 90))
    # hillside + mine shaft
    draw.polygon([(x0, y1), (x0, y1 - 34), (x0 + 90, y1 - 44), (x1, y1 - 20),
                  (x1, y1)], fill=(60, 70, 44))
    draw.rectangle([x0 + 78, y1 - 40, x0 + 108, y1 - 8], fill=(20, 16, 12))
    draw.rectangle([x0 + 70, y1 - 48, x0 + 116, y1 - 40], fill=(120, 90, 50))
    # flood water waves
    for wy in [y1 - 14, y1 - 6]:
        for wx in range(x0 + 6, x1 - 6, 22):
            draw.arc([wx, wy - 5, wx + 18, wy + 5], 180, 360,
                     fill=(120, 190, 220), width=2)
    # rescue helmet + lamp
    draw.arc([x0 + 140, y1 - 34, x0 + 170, y1 - 12], 180, 360, fill=(255, 210, 63))
    draw.rectangle([x0 + 140, y1 - 24, x0 + 170, y1 - 20], fill=(255, 210, 63))
    draw.ellipse([x0 + 152, y1 - 36, x0 + 158, y1 - 30], fill=(255, 240, 180))


def scene_giza(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(240, 222, 190))
    # ring road curve
    draw.arc([x0 - 30, y1 - 34, x0 + 220, y1 + 26], 180, 360, fill=(90, 90, 96),
             width=10)
    # tanker truck
    draw.rectangle([x0 + 60, y1 - 34, x0 + 118, y1 - 16], fill=(200, 200, 205))
    draw.rectangle([x0 + 118, y1 - 30, x0 + 138, y1 - 16], fill=(200, 60, 50))
    draw.ellipse([x0 + 62, y1 - 52, x0 + 78, y1 - 36], fill=(255, 140, 40))
    draw.ellipse([x0 + 70, y1 - 60, x0 + 92, y1 - 38], fill=(255, 190, 80))
    for wx in [x0 + 68, x0 + 96, x0 + 124]:
        draw.ellipse([wx, y1 - 16, wx + 10, y1 - 6], fill=(20, 20, 22))
    # burnt cars
    for cx in [x0 + 148, x0 + 168]:
        draw.rectangle([cx, y1 - 24, cx + 16, y1 - 14], fill=(40, 38, 36))
        draw.ellipse([cx + 2, y1 - 14, cx + 7, y1 - 9], fill=(15, 15, 15))
        draw.ellipse([cx + 9, y1 - 14, cx + 14, y1 - 9], fill=(15, 15, 15))
    # pyramids hint, far right
    draw.polygon([(x0 + 176, y1 - 12), (x0 + 186, y1 - 30), (x0 + 194, y1 - 12)],
                 fill=(190, 160, 110))


def scene_flinders(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(238, 214, 170))
    # island shape
    draw.ellipse([x0 + 10, y1 - 34, x0 + 120, y1 - 6], fill=(110, 140, 80))
    draw.ellipse([x0 + 120, y1 - 26, x0 + 186, y1 - 6], fill=(130, 150, 90))
    # trees
    for tx, ty in [(30, 34), (52, 30), (76, 36), (100, 30), (140, 30), (162, 34)]:
        draw.polygon([(x0 + tx, y1 - ty - 10), (x0 + tx - 6, y1 - ty + 2),
                      (x0 + tx + 6, y1 - ty + 2)], fill=(40, 90, 40))
    # fire front + smoke
    for fx in [x0 + 60, x0 + 96, x0 + 132]:
        draw.polygon([(fx, y1 - 26), (fx - 8, y1 - 8), (fx + 8, y1 - 8)],
                     fill=(255, 120, 30))
        draw.polygon([(fx, y1 - 20), (fx - 4, y1 - 8), (fx + 4, y1 - 8)],
                     fill=(255, 200, 80))
    draw.ellipse([x0 + 150, y0 + 4, x0 + 176, y0 + 22], fill=(120, 112, 104))
    draw.ellipse([x0 + 168, y0 + 10, x0 + 188, y0 + 26], fill=(140, 132, 124))


SCENES = {
    "storm": scene_storm, "kuwait": scene_kuwait, "europe": scene_europe,
    "tariffs": scene_tariffs, "kyiv": scene_kyiv, "ebola": scene_ebola,
    "pyongyang": scene_pyongyang, "seoul": scene_seoul, "gaza": scene_gaza,
    "bangkok": scene_bangkok, "bogor": scene_bogor, "giza": scene_giza,
    "flinders": scene_flinders,
}


# ---------------------------------------------------------------- layout
# Short one-liners for the two-column list (must fit one line each).
MORE_SHORT = [
    ("Hong Kong", "Tai Po fire, a year on; 168 died", "EAST ASIA"),
    ("Nairobi", "Court halts US Ebola quarantine site", "AFRICA"),
    ("SE Asia", "Nvidia halts AI servers to 4 nations", "S & SE ASIA"),
    ("Buenos Aires", "Senate moves to suspend primaries", "LATIN AMERICA"),
    ("London", "UK-EU treaty text out; 10-year clause", "EUROPE"),
    ("London", "Net migration falls to 77,000", "EUROPE"),
    ("Ibiza", "Diesel tanker sinks; one crew dies", "EUROPE"),
    ("Paris", "Depardieu to stand trial for rape", "EUROPE"),
    ("Stockholm", "Centre backs right-wing PM", "EUROPE"),
    ("Jazan", "Saudi refinery attack kills one", "MIDDLE EAST"),
    ("Baghdad", "Kurds protest Baghdad oil move", "MIDDLE EAST"),
    ("Jerusalem", "8 Frenchmen jailed for life over IS", "MIDDLE EAST"),
    ("Doha", "Thousands of Kurds protest", "MIDDLE EAST"),
    ("Bissau", "Junta delays elections to 2028", "AFRICA"),
    ("Nairobi", "Cult leader guilty of terror", "AFRICA"),
    ("Conakry", "Guinea orders capital clean-up", "AFRICA"),
    ("Edo", "Gunmen free 46 abducted schoolgirls", "AFRICA"),
    ("Mumbai", "India marks 18 years since 26/11", "S & SE ASIA"),
    ("New Delhi", "India asks Netflix to drop a drama", "S & SE ASIA"),
    ("Kathmandu", "Nepal to declare 2,000 missing dead", "S & SE ASIA"),
    ("Dhaka", "Police tear-gas garment workers", "S & SE ASIA"),
    ("Melbourne", "Sinner out of Australian Open", "OCEANIA"),
    ("Washington", "Trump urges Putin to 'pull back'", "N AMERICA"),
    ("Washington", "Trump calls GDP data 'fake'", "N AMERICA"),
    ("Mexico City", "Mexico seeks US talks on SpaceX", "N AMERICA"),
    ("Caracas", "Venezuela debt put at $237.5bn", "LATIN AMERICA"),
    ("Canary Islands", "2,000 migrants in a day, a record", "EUROPE"),
    ("Miami", "FedEx jet leaves the runway", "N AMERICA"),
    ("California", "King tides batter coast; 9m waves", "N AMERICA"),
    ("Paris", "Eurostar strike strands travellers", "EUROPE"),
    ("Warsaw", "Poland takes two more F-35s", "EUROPE"),
    ("Belgrade", "Serbia sets presidential vote date", "EUROPE"),
    ("Madrid", "Spain can freeze crypto accounts", "EUROPE"),
    ("Freetown", "Sierra Leone maternal deaths plunge", "AFRICA"),
    ("Cape Town", "Court ends apartheid-era case", "AFRICA"),
    ("Brasilia", "Brazil hits back at tariff plan", "LATIN AMERICA"),
    ("Canberra", "Australia may miss 2035 target", "OCEANIA"),
    ("Geneva", "Gukesh v Sindarov, game two", "EUROPE"),
    ("Orbit", "FCC clears SpaceX mega-satellites", "WORLD & SPACE"),
    ("Naypyitaw", "Myanmar fully defies ICJ ruling", "S & SE ASIA"),
    ("Khartoum", "Families return to war-left homes", "AFRICA"),
]

TIMELINE_SHORT = [
    ("00:51", "Seoul: BOK to 3.25%"),
    ("05:01", "Pyongyang: Kim nukes call"),
    ("07:46", "Bunia: Ebola 12,000+"),
    ("08:15", "Bangkok: refinery fire out"),
    ("10:51", "Odesa: grain ship hit"),
    ("11:00", "Kuwait: drones strike site"),
    ("13:23", "Gaza: Katz threat"),
    ("15:19", "Rome: two Italians dead"),
    ("17:16", "Bissau: vote delayed"),
    ("23:35", "Brussels: no budget deal"),
]

LANDMASK = [
    "............................................................",
    "..................#####.....................................",
    "..#############.....................#######################.",
    "...#############..............####..#######################.",
    "...#############............########.######################.",
    "....##########..............########.#####################..",
    "....#########...............#######.####################....",
    "....########................#######...###################...",
    ".....####....................####..########################.",
    ".......####................###########.################.....",
    "..............#####..........##########...############......",
    ".............#######........########......######............",
    ".............######.........#######......########...........",
    ".............######.........######........######............",
    "..............#####........#####............................",
    "..............####.........####...#.........................",
    "..............####.........####.............................",
    "...............###..........###.............########........",
    "...............##.................................#######...",
    "...............##..................................#####....",
    ".........................................................##.",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
    "............................................................",
]

PIN_OFFSETS = {1: (8, -2), 2: (4, 6), 3: (-6, -4), 4: (-8, 0), 5: (0, 0),
               6: (0, 0), 7: (-10, 2), 8: (8, 0), 9: (12, -8), 10: (0, 0),
               11: (-8, 4), 12: (-2, 10), 13: (0, 0)}


def region_counts():
    counts = {r: 0 for r in REGION_COLORS}
    for s in ALL_STORIES:
        counts[s["region"]] += 1
    for _, _, r in MORE_SHORT:
        counts[r] += 1
    return counts


def draw_top_bar(draw):
    draw.rectangle([0, 0, W, 20], fill=NAVY)
    draw.text((MARGIN, 4), "THE WORLD IN ONE DAY", font=F_BOLD(12),
              fill=(255, 255, 255))
    right = f"{TOTAL} STORIES · NINE REGIONS · ALL FROM THURSDAY 26 NOVEMBER 2026"
    f = F_BOLD(11)
    draw.text((W - MARGIN - text_w(draw, right, f), 4), right, font=f,
              fill=(255, 255, 255))


def draw_masthead(draw):
    title = "Thursday 26 November 2026"
    f = F_SERIF(50)
    draw.text(((W - text_w(draw, title, f)) / 2, 24), title, font=f, fill=INK)
    kicker = ("Storm leaves nearly a million Americans without power · "
              "Drone attack kills two Italians in Kuwait · "
              "EU summit ends with no budget deal")
    kf = shrink_to(draw, kicker, F_BOLD(13), W - 2 * MARGIN)
    draw.text(((W - text_w(draw, kicker, kf)) / 2, 76), kicker, font=kf,
              fill=RED)
    rule(draw, MARGIN, 92, W - 2 * MARGIN, color=INK, width=2)


def draw_stats(draw):
    y = 96
    col_w = (W - 2 * MARGIN) / 6
    for i, (num, label) in enumerate(STATS):
        x = MARGIN + i * col_w
        if i:
            draw.line([x - 3, y + 2, x - 3, y + 40], fill=(200, 196, 184), width=1)
        nf = F_BOLD(24)
        draw.text((x + 4, y), num, font=nf, fill=INK)
        lf = F_SANS(10)
        lines = wrap_to(draw, label, lf, col_w - 12)
        ly = y + 28
        for ln in lines[:2]:
            draw.text((x + 4, ly), ln, font=lf, fill=GREY)
            ly += 11
    rule(draw, MARGIN, 142, W - 2 * MARGIN, color=INK, width=1)


def draw_region_bar(draw):
    counts = region_counts()
    y, h = 146, 18
    seg_w = (W - 2 * MARGIN) / 9
    for i, region in enumerate(REGION_COLORS):
        x = MARGIN + i * seg_w
        draw.rectangle([x, y, x + seg_w - 1, y + h], fill=REGION_COLORS[region])
        label = f"{region} {counts[region]}"
        f = F_BOLD(9)
        tw = text_w(draw, label, f)
        draw.text((x + (seg_w - tw) / 2, y + 4), label, font=f,
                  fill=(255, 255, 255))


def draw_timeline(draw):
    y0, y1 = 168, 200
    draw.rectangle([MARGIN, y0, MARGIN + 96, y1], fill=NAVY)
    draw.text((MARGIN + 8, y0 + 5), "THE DAY", font=F_BOLD(11),
              fill=(255, 255, 255))
    draw.text((MARGIN + 8, y0 + 18), "IN UTC", font=F_BOLD(11),
              fill=(255, 255, 255))
    lx0, lx1 = MARGIN + 108, W - MARGIN
    mid = (y0 + y1) // 2
    draw.line([lx0, mid, lx1, mid], fill=NAVY, width=2)
    n = len(TIMELINE_SHORT)
    for i, (t, txt) in enumerate(TIMELINE_SHORT):
        cx = lx0 + (i + 0.5) * (lx1 - lx0) / n
        draw.ellipse([cx - 4, mid - 4, cx + 4, mid + 4], fill=NAVY,
                     outline=(255, 255, 255), width=1)
        label = f"{t}  {txt}"
        f = F_BOLD(8)
        tw = text_w(draw, label, f)
        lx = min(max(cx - tw / 2, lx0), lx1 - tw)
        ly = mid - 15 if i % 2 == 0 else mid + 7
        draw.text((lx, ly), label, font=f, fill=INK)


def draw_hero(draw, story, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=1)
    img_h = 110
    SCENES[story["scene"]](draw, (x + 1, y + 1, x + w - 1, y + 1 + img_h))
    num_badge(draw, x + 6, y + 6, story["n"], d=22)
    ty = y + img_h + 6
    # kicker line + tag chip
    kick = f"{story['place']} · {story['region']} · {story['topic']}"
    kf = shrink_to(draw, kick, F_BOLD(10), w - 78)
    draw.text((x + 8, ty), kick, font=kf, fill=RED)
    tag_chip_right(draw, x + w - 8, ty - 1, story["tag"])
    # headline, up to 2 lines
    hf, hlines = fit_block(draw, story["title"], F_BOLD(16), w - 16, 2,
                           min_size=14)
    hy = ty + 17
    for ln in hlines:
        draw.text((x + 8, hy), ln, font=hf, fill=INK)
        hy += int(hf.size * 1.2)
    # body, up to 2 lines
    bf, blines = fit_block(draw, story["body"], F_SANS(11), w - 16, 2,
                           min_size=9)
    by = hy + 2
    for ln in blines:
        draw.text((x + 8, by), ln, font=bf, fill=(40, 40, 40))
        by += int(bf.size * 1.2) + 1
    # sources
    sf = F_SANS(8)
    draw.text((x + 8, y + h - 12), story["src"], font=sf, fill=GREY)


def draw_small(draw, story, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=1)
    img_h = 48
    SCENES[story["scene"]](draw, (x + 1, y + 1, x + w - 1, y + 1 + img_h))
    num_badge(draw, x + 5, y + 5, story["n"], d=18)
    ty = y + img_h + 5
    kick = (f"{story['place']} · {story['topic']}"
            if len(story["place"]) <= 12 else story["place"])
    kf = shrink_to(draw, kick, F_BOLD(9), w - 82, min_size=8)
    draw.text((x + 6, ty), kick, font=kf, fill=RED)
    tag_chip_right(draw, x + w - 6, ty - 1, story["tag"])
    hf, hlines = fit_block(draw, story["title"], F_BOLD(12), w - 12, 2,
                           min_size=10)
    hy = ty + 14
    for ln in hlines:
        draw.text((x + 6, hy), ln, font=hf, fill=INK)
        hy += int(hf.size * 1.15)
    bf, blines = fit_block(draw, story["body"], F_SANS(10), w - 12, 2,
                           min_size=8)
    by = hy + 1
    for ln in blines:
        draw.text((x + 6, by), ln, font=bf, fill=(40, 40, 40))
        by += int(bf.size * 1.15) + 1


def draw_map_panel(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=1)
    draw.text((x + 10, y + 8), "WHERE IT HAPPENED", font=F_BOLD(13), fill=INK)
    draw.text((x + 10, y + 26),
              "pins 1–13 = pictured stories, coloured by region",
              font=F_SANS(9), fill=GREY)
    mx0 = x + (w - 360) // 2
    my0 = y + 52
    dot = (96, 92, 82)
    for r, row in enumerate(LANDMASK):
        for c, ch in enumerate(row):
            if ch == "#":
                draw.ellipse([mx0 + c * 6, my0 + r * 6,
                              mx0 + c * 6 + 3, my0 + r * 6 + 3], fill=dot)
    # pins
    pf = F_BOLD(8)
    for s in ALL_STORIES:
        px = mx0 + (s["lon"] + 180)
        py = my0 + (90 - s["lat"])
        ox, oy = PIN_OFFSETS.get(s["n"], (0, 0))
        px, py = px + ox, py + oy
        col = REGION_COLORS[s["region"]]
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=col,
                     outline=(255, 255, 255), width=1)
        ns = str(s["n"])
        draw.text((px - text_w(draw, ns, pf) / 2, py - 6), ns, font=pf,
                  fill=(255, 255, 255))
    # region legend, 3x3
    ly = my0 + 186
    items = list(REGION_COLORS.items())
    for i, (region, col) in enumerate(items):
        lx = x + 12 + (i % 3) * 128
        lyy = ly + (i // 3) * 15
        draw.rectangle([lx, lyy, lx + 9, lyy + 9], fill=col)
        draw.text((lx + 13, lyy - 1), region, font=F_BOLD(8), fill=INK)


def draw_more_list(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=1)
    head = f"ALSO ON 26 NOVEMBER — {len(MORE_SHORT)} MORE STORIES"
    draw.text((x + 10, y + 8), head, font=F_BOLD(13), fill=INK)
    draw.text((x + 10, y + 26),
              "numbered, coloured by region — every one first reported Thursday",
              font=F_SANS(9), fill=GREY)
    rule(draw, x + 10, y + 40, w - 20, color=(200, 196, 184), width=1)
    col_w = (w - 28) // 2
    rows = (len(MORE_SHORT) + 1) // 2
    row_h = (h - 48) / rows
    for i, (city, text, region) in enumerate(MORE_SHORT):
        col = i // rows
        r = i % rows
        lx = x + 10 + col * (col_w + 8)
        ly = y + 46 + r * row_h
        n = 14 + i
        draw.rectangle([lx, ly + 1, lx + 3, ly + 10],
                       fill=REGION_COLORS[region])
        line = f"{n}. {city}: {text}"
        f = F_BOLD(10)
        while text_w(draw, line, f) > col_w - 8 and f.size > 8:
            f = rebuild(f, f.size - 1)
        draw.text((lx + 7, ly), line, font=f, fill=INK)


def draw_footer(draw):
    y = 962
    rule(draw, MARGIN, y, W - 2 * MARGIN, color=RED, width=2)
    # DATE CHECK
    lab = "DATE CHECK"
    lf = F_BOLD(10)
    draw.text((MARGIN, y + 5), lab, font=lf, fill=RED)
    dc = ("Every story happened or was first reported Thu 26 Nov 2026 in some "
          "time zone; read to 24:00 UTC. CARRY-OVER, FLAGGED: US tariff plan "
          "proposed Wed 25 Nov (Thu = backlash) · Macy's parade postponement "
          "announced Wed 25 Nov evening (Thu = the storm) · Giza tanker "
          "crashed Wed 25 Nov evening (Thu = toll 31 + driver held) · Tai Po "
          "fire was 26 Nov 2025 (Thu = 1st anniversary) · Costa's €1.78tn "
          "plan tabled 21 Nov (Thu's summit rejected it).")
    df = F_SANS(10)
    lines = wrap_to(draw, dc, df, W - 2 * MARGIN - 92)
    ly = y + 5
    for ln in lines:
        draw.text((MARGIN + 92, ly), ln, font=df, fill=INK)
        ly += 11
    # HOW SURE
    hy = ly + 2
    draw.text((MARGIN, hy), "HOW SURE", font=lf, fill=RED)
    hs = ("OFFICIAL — a government, court or agency's own word · CONFIRMED — "
          "two or more major outlets · REPORTED — one outlet so far · "
          "CLAIM — one side's account, unverified")
    hf = F_SANS(9)
    hlines = wrap_to(draw, hs, hf, W - 2 * MARGIN - 92)
    ly = hy
    for ln in hlines:
        draw.text((MARGIN + 92, ly), ln, font=hf, fill=INK)
        ly += 10
    # sources
    sy = ly + 2
    src = ("Sources: AP · AFP · Al Jazeera · ANSA · BOK · Dawn · DW · Euronews · "
           "KCNA · NPR · PowerOutage.us · Reuters · SCMP · Straits Times · "
           "USTR · Yonhap. Timeline: first reported in those feeds. "
           "Pictures and map drawn in code.")
    sf = F_SANS(8)
    slines = wrap_to(draw, src, sf, W - 2 * MARGIN)
    ly = sy
    for ln in slines:
        draw.text((MARGIN, ly), ln, font=sf, fill=GREY)
        ly += 9


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_top_bar(draw)
    draw_masthead(draw)
    draw_stats(draw)
    draw_region_bar(draw)
    draw_timeline(draw)
    # heroes
    hw = (W - 2 * MARGIN - 16) // 3
    for i, story in enumerate(HEROES):
        draw_hero(draw, story, MARGIN + i * (hw + 8), 204, hw, 216)
    # small rows
    sw = (W - 2 * MARGIN - 4 * 6) // 5
    for r in range(2):
        for c in range(5):
            story = SMALL[r * 5 + c]
            draw_small(draw, story, MARGIN + c * (sw + 6), 424 + r * 122,
                       sw, 118)
    # bottom: map + more list
    draw_map_panel(draw, MARGIN, 668, 396, 292)
    draw_more_list(draw, MARGIN + 404, 668, 592, 292)
    draw_footer(draw)
    return img


def main():
    img = build()
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", "PNG")
    img.save("entry.png", "PNG")
    data = open("/output/entry.png", "rb").read()
    print("size:", img.size, "bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
