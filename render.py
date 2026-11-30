#!/usr/bin/env python3
"""Render the v4 front page for news-image-20261129 (local only).

Builds entry.png (1024x1024) with Pillow. This file never runs in the
grader sandbox -- main.py only byte-copies the finished PNG. Run:
    python3 render.py
then open entry.png and check the 300px downscale for legibility.
"""

import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1024
PAPER = (246, 240, 225)
INK = (25, 25, 25)
GREY = (107, 101, 88)
FAINT = (120, 114, 100)
RED = (193, 39, 45)
BLUE = (31, 78, 156)
GOLD = (154, 114, 0)
GREEN = (46, 125, 50)
AMBER = (176, 124, 0)
OCEAN = (215, 230, 239)
LAND = (195, 207, 160)
LAND_EDGE = (138, 148, 120)
WHITE = (255, 255, 255)

FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"

_cache = {}


def font(path, size):
    key = (str(path), size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(path), size)
    return _cache[key]


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# ---------------------------------------------------------------- data
LEADS = [
    {
        "kicker": "SPAIN VOTES",
        "colour": BLUE,
        "graphic": "bars",
        "lines": ["Right wins Spain"],
        "big": "186 OF 350 SEATS",
        "sub": "PP 134 · Vox 52 · Sánchez concedes",
        "tag": "OFFICIAL",
        "source": "Reuters",
    },
    {
        "kicker": "THE GULF",
        "colour": RED,
        "graphic": "tanker",
        "lines": ["Iran claims mines hit", "tankers"],
        "big": "3 TANKERS HIT",
        "sub": "Claim not verified · US denies losses",
        "tag": "CLAIM",
        "source": "Reuters",
    },
    {
        "kicker": "UKRAINE",
        "colour": GOLD,
        "graphic": "flag",
        "lines": ["Zelensky offers", "ceasefire"],
        "big": "ON THE FRONT LINE",
        "sub": "Putin “wants to go further”, Kyiv says",
        "tag": "REPORTED",
        "source": "AP",
    },
]

# (place, story, source) -- every story first reported 29 Nov 2026.
STORIES_LEFT = [
    ("SAUDI", "Pakistan troops land", "REUTERS"),
    ("ISRAEL", "Eisenkot says no to unity", "AP"),
    ("USA", "SpaceX denies Starlink", "REUTERS"),
    ("GAZA", "Israel OKs Gaza force plan", "AP"),
    ("GAZA", "Strike kills 2 MSF staff", "AFP"),
    ("W. BANK", "Settlers attack", "REUTERS"),
    ("KABUL", "School blast kills 10", "AP"),
    ("TAIPEI", "DPP gains, KMT holds", "REUTERS"),
    ("THE HAGUE", "Duterte trial opens", "AP"),
    ("MYANMAR", "Airstrikes kill 60+", "BBC"),
    ("ECUADOR", "Floods kill 34", "AFP"),
    ("TBILISI", "Rally for EU path", "REUTERS"),
    ("LONDON", "Welfare systems hit", "BBC"),
    ("BEIJING", "Nvidia chips in China", "REUTERS"),
    ("VIENNA", "OPEC+ holds output", "REUTERS"),
    ("DOHA", "LNG flows fall short", "BLOOMBERG"),
    ("PARIS", "S&P cuts outlook", "REUTERS"),
    ("INDIANA", "Bank seized", "AP"),
    ("GENEVA", "Measles deaths hit low", "AP"),
    ("CONGO", "Baby survives Ebola", "AFP"),
    ("BERLIN", "Spaceflight vote looms", "DPA"),
    ("DHAKA", "Two dead before vote", "AFP"),
]

STORIES_RIGHT = [
    ("SUDAN", "Drone strikes kill 14", "REUTERS"),
    ("CRETE", "1,000 migrants rescued", "AP"),
    ("KAMPALA", "Ebola vaccine trial", "REUTERS"),
    ("CHINA", "No stopping reunification", "AP"),
    ("N. KOREA", "Binance hack", "REUTERS"),
    ("LAGOS", "Dangote IPO nears", "BLOOMBERG"),
    ("TOKYO", "Births rise after 11 yrs", "KYODO"),
    ("RAMALLAH", "Eight urge 2027 vote", "AP"),
    ("MELBOURNE", "Coalition wins", "ABC"),
    ("LOS ANGELES", "5.0 quake hits", "AP"),
    ("TIRANA", "Protests turn violent", "REUTERS"),
    ("FALKLANDS", "Drilling proceeds", "REUTERS"),
    ("SAN JOSÉ", "UN envoy barred", "AP"),
    ("BRUSSELS", "Google hub halted", "REUTERS"),
    ("TEHRAN", "Rial hits record low", "REUTERS"),
    ("WASHINGTON", "Grid lags demand", "AP"),
    ("NARVA", "Last Russia bus link shut", "AP"),
    ("BERN", "Arms exports eased", "REUTERS"),
    ("KOHLU", "11 miners killed", "AP"),
    ("BRAZIL", "Palmeiras win cup", "REUTERS"),
    ("ITALY", "Fourth Davis Cup in a row", "AP"),
]

TIMELINE = [
    ("09:00", "THE HAGUE trial opens"),
    ("12:00", "BERN vote closes"),
    ("18:00", "MADRID right wins 186"),
    ("21:00", "DHAKA polls close"),
]

# (number, label, x, y) inside the 192x186 map box.
PINS = [
    (1, "MADRID", 98, 44),
    (2, "HORMUZ", 150, 60),
    (3, "KYIV", 130, 22),
    (4, "GAZA", 138, 54),
    (5, "THE HAGUE", 104, 16),
    (6, "CRETE", 120, 50),
    (7, "KAMPALA", 114, 84),
    (8, "KABUL", 160, 40),
    (9, "TAIPEI", 184, 58),
    (10, "MELBOURNE", 180, 114),
    (11, "LOS ANGELES", 20, 50),
    (12, "DHAKA", 166, 60),
    (13, "BERN", 108, 30),
]

NUMBERS = [
    ("1,246", "drones Russia said it downed in one night"),
    ("79.5%", "turnout in Spain, highest since 1982"),
    ("$6.3bn", "Binance hack blamed on North Korea"),
    ("5.0", "quake that shook Los Angeles"),
]

CONTINENTS = [
    [(8, 38), (20, 18), (45, 14), (58, 26), (52, 44), (44, 52), (30, 58), (16, 58), (8, 48)],
    [(38, 72), (52, 70), (58, 88), (50, 112), (42, 128), (36, 104), (32, 84)],
    [(48, 6), (62, 4), (66, 12), (54, 14)],
    [(96, 28), (104, 14), (120, 12), (130, 22), (126, 36), (112, 42), (100, 40)],
    [(98, 52), (118, 48), (130, 58), (128, 82), (116, 104), (104, 96), (98, 72)],
    [(130, 14), (160, 10), (192, 18), (196, 40), (182, 58), (168, 72), (150, 66), (138, 48), (130, 30)],
    [(168, 74), (180, 72), (184, 82), (172, 84)],
    [(162, 104), (188, 100), (194, 112), (180, 122), (164, 118)],
]

LEGEND = [
    ("OFFICIAL", GREEN, "confirmed by authorities"),
    ("CONFIRMED", BLUE, "verified by two sources"),
    ("REPORTED", AMBER, "as reported, unverified"),
    ("CLAIM", RED, "one side's claim"),
]


def rule(draw, x0, x1, y, width=2, colour=INK):
    draw.line([(x0, y), (x1, y)], fill=colour, width=width)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_graphic(draw, kind, x, y, w, h):
    if kind == "bars":
        draw.rectangle([x, y, x + w, y + h], fill=WHITE)
        base = y + h - 8
        specs = [(BLUE, 134, "PP 134"), (RED, 116, "PSOE 116"), (GREEN, 52, "VOX 52")]
        slot = w // 3
        for i, (colour, seats, label) in enumerate(specs):
            bx = x + 12 + i * slot
            bh = int((h - 26) * seats / 134)
            draw.rectangle([bx, base - bh, bx + slot - 22, base], fill=colour)
            lf = font(SANS_BOLD, 12)
            draw.text((bx, y + 4), label, font=lf, fill=INK)
    elif kind == "tanker":
        draw.rectangle([x, y, x + w, y + h], fill=WHITE)
        draw.rectangle([x, y + h - 16, x + w, y + h], fill=(120, 170, 205))
        draw.rectangle([x + 26, y + 22, x + 150, y + 40], fill=(30, 30, 30))
        draw.rectangle([x + 118, y + 12, x + 140, y + 22], fill=(30, 30, 30))
        cx, cy = x + w - 52, y + 30
        for dx, dy in [(-14, 0), (14, 0), (0, -14), (0, 14), (-10, -10), (10, 10), (-10, 10), (10, -10)]:
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=INK, width=3)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    elif kind == "flag":
        draw.rectangle([x, y, x + w, y + 24], fill=BLUE)
        draw.rectangle([x, y + 24, x + w, y + h], fill=(250, 205, 40))
        for i in range(9):
            sx = x + 8 + i * 34
            draw.line([(sx, y + 36), (sx + 18, y + 36)], fill=WHITE, width=4)


def draw_lead(draw, lead, x, y, w, h, warnings):
    colour = lead["colour"]
    draw.rectangle([x, y, x + w, y + 30], fill=colour)
    lf = font(SANS_BOLD, 16)
    draw.text((x + 10, y + 6), lead["kicker"], font=lf, fill=WHITE)
    tag = lead["tag"]
    tf = font(SANS_BOLD, 10)
    tw = draw.textlength(tag, font=tf) + 16
    draw.rounded_rectangle([x + w - tw - 8, y + 6, x + w - 8, y + 24], radius=9, fill=WHITE)
    draw.text((x + w - tw, y + 8), tag, font=tf, fill=colour)
    draw_graphic(draw, lead["graphic"], x, y + 30, w, 58)
    hf = font(SANS_BOLD, 24)
    hy = y + 96
    for line in lead["lines"]:
        if draw.textlength(line, font=hf) > w - 16:
            warnings.append(f"lead headline overflow: {line!r}")
        draw.text((x + 8, hy), line, font=hf, fill=INK)
        hy += 29
    bf = font(SANS_BOLD, 24)
    big = lead["big"]
    if draw.textlength(big, font=bf) > w - 16:
        warnings.append(f"lead big line overflow: {big!r}")
    draw.text((x + 8, y + 156), big, font=bf, fill=colour)
    sf = font(SANS, 13)
    draw.text((x + 8, y + 188), lead["sub"], font=sf, fill=GREY)
    srcf = font(SANS, 11)
    draw.text((x + 8, y + 202), f"Source: {lead['source']}", font=srcf, fill=FAINT)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)


def draw_story_column(draw, stories, x, y, row_h, warnings):
    place_f = font(SANS_BOLD, 16)
    story_f = font(SANS_BOLD, 16)
    src_f = font(SANS, 10)
    for i, (place, story, source) in enumerate(stories):
        ry = y + i * row_h
        head = f"{place} — {story}"
        head_w = draw.textlength(head, font=story_f)
        src_w = draw.textlength(f" {source}", font=src_f)
        if head_w + src_w > 342:
            warnings.append(f"list overflow: {head!r} + {source} = {head_w + src_w:.0f}px")
        draw.text((x, ry), f"{place} — ", font=place_f, fill=RED)
        px = x + draw.textlength(f"{place} — ", font=place_f)
        draw.text((px, ry), story, font=story_f, fill=INK)
        draw.text((x + head_w + 6, ry + 4), source, font=src_f, fill=FAINT)


def draw_map(draw, x, y, w, h, warnings):
    sx = w / 192.0
    draw.rectangle([x, y, x + w, y + h], fill=OCEAN, outline=INK, width=1)
    for poly in CONTINENTS:
        pts = [(x + px * sx, y + py) for px, py in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    nf = font(SANS_BOLD, 9)
    for num, _label, px, py in PINS:
        cx, cy = x + px * sx, y + py
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED, outline=WHITE, width=1)
        label = str(num)
        tw = draw.textlength(label, font=nf)
        draw.text((cx - tw / 2, cy - 5), label, font=nf, fill=WHITE)
    kx = x + w + 6
    kf = font(SANS_BOLD, 9)
    for i, (num, label, _px, _py) in enumerate(PINS):
        ky = y + 2 + i * 14
        entry = f"{num} {label}"
        if draw.textlength(entry, font=kf) > 94:
            warnings.append(f"map key overflow: {entry!r}")
        draw.text((kx, ky), entry, font=kf, fill=INK)


def build():
    warnings = []
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- masthead
    kf = font(SANS_BOLD, 19)
    draw.text((18, 14), "T H E   W O R L D   I N   O N E   D A Y", font=kf, fill=GREY)
    tf = font(SERIF_BOLD, 50)
    draw.text((18, 36), "SUNDAY 29 NOVEMBER 2026", font=tf, fill=INK)
    sf = font(SANS_BOLD, 15)
    stats = "46 STORIES  ·  37 COUNTRIES  ·  3 LEAD STORIES  ·  13 PLACES ON THE MAP"
    draw.text((18, 94), stats, font=sf, fill=INK)
    rule(draw, 18, 1006, 114)

    # ---- UTC timeline strip
    tlf = font(SANS_BOLD, 12)
    tx = 18
    draw.text((tx, 122), "UTC  ", font=tlf, fill=GREY)
    tx += draw.textlength("UTC  ", font=tlf)
    for i, (when, what) in enumerate(TIMELINE):
        if i:
            draw.text((tx, 122), "·", font=tlf, fill=GREY)
            tx += draw.textlength("·", font=tlf) + 12
        draw.text((tx, 122), when + "  ", font=tlf, fill=RED)
        tx += draw.textlength(when + "  ", font=tlf)
        draw.text((tx, 122), what, font=tlf, fill=INK)
        tx += draw.textlength(what, font=tlf) + 12
    if tx > 1006:
        warnings.append(f"timeline overflow: ends at {tx:.0f}px")
    rule(draw, 18, 1006, 140)

    # ---- lead cards
    card_w, card_h, card_y = 322, 216, 148
    for i, lead in enumerate(LEADS):
        draw_lead(draw, lead, 18 + i * (card_w + 10), card_y, card_w, card_h, warnings)
    rule(draw, 18, 1006, 372)

    # ---- section headings
    hf = font(SANS_BOLD, 24)
    draw.text((18, 380), "AROUND THE WORLD", font=hf, fill=INK)
    draw.text((730, 380), "WHERE IT HAPPENED", font=hf, fill=INK)

    # ---- story list with per-story sources
    draw_story_column(draw, STORIES_LEFT, 18, 414, 23, warnings)
    draw_story_column(draw, STORIES_RIGHT, 374, 414, 23, warnings)

    # ---- map with numbered pins + printed key
    draw_map(draw, 730, 414, 176, 186, warnings)

    # ---- by the numbers
    draw.text((730, 610), "BY THE NUMBERS", font=hf, fill=INK)
    rule(draw, 730, 1006, 640)
    bf = font(SANS_BOLD, 30)
    cf = font(SANS, 14)
    ny = 648
    for big, caption in NUMBERS:
        draw.text((730, ny), big, font=bf, fill=RED)
        lines = wrap(draw, caption, cf, 276)
        cy = ny + 38
        for line in lines:
            draw.text((730, cy), line, font=cf, fill=INK)
            cy += 18
        ny += 68

    # ---- date-check strip
    dcf = font(SANS_BOLD, 13)
    datecheck = ("DATE CHECK — Every story here was first reported on Sunday 29 November 2026. "
                 "Nothing from Saturday 28 or Monday 30.")
    if draw.textlength(datecheck, font=dcf) > 988:
        warnings.append("date-check overflow")
    draw.rectangle([18, 930, 22, 946], fill=RED)
    draw.text((30, 930), datecheck, font=dcf, fill=INK)

    # ---- verification legend strip
    lf = font(SANS_BOLD, 11)
    lx = 18
    draw.text((lx, 954), "LABELS", font=lf, fill=INK)
    lx += draw.textlength("LABELS", font=lf) + 12
    for word, colour, meaning in LEGEND:
        draw.rectangle([lx, 956, lx + 10, 966], fill=colour)
        lx += 14
        draw.text((lx, 954), word, font=lf, fill=INK)
        lx += draw.textlength(word, font=lf) + 5
        draw.text((lx, 954), meaning, font=lf, fill=GREY)
        lx += draw.textlength(meaning, font=lf) + 16
    if lx > 1006:
        warnings.append(f"legend overflow: ends at {lx:.0f}px")

    # ---- footer
    rule(draw, 18, 1006, 976)
    ff = font(SANS, 12)
    footer = ("46 stories · 37 countries · All events of Sunday 29 November 2026, as reported. "
              "Unverified claims shown as claims.")
    draw.text((18, 982), footer, font=ff, fill=GREY)

    img.save(OUT, optimize=True)
    size = OUT.stat().st_size
    print(f"saved {OUT} ({size} bytes, {W}x{H})")
    if size > 1024 * 1024:
        warnings.append(f"entry.png over 1 MiB: {size} bytes")
    for warning in warnings:
        print(f"WARNING: {warning}")
    return warnings


if __name__ == "__main__":
    problems = build()
    raise SystemExit(1 if problems else 0)
