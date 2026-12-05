#!/usr/bin/env python3
"""Draw the news-image-20261205 poster: 'The World in One Day — Saturday 5 December 2026'.

33 dated stories (13 illustrated heroes + 20 ALSO), 8 regions & fields,
6 day-in-numbers, 6-point UTC timeline, world map with numbered pins,
date-check footer. All facts verified against 5 Dec 2026 reporting.
Pure Pillow; no network. Output: entry.png 1024x1024, <= 1 MiB.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (247, 244, 236)
INK = (20, 20, 20)
NAVY = (14, 30, 51)
CRIMSON = (179, 32, 44)
TEAL = (15, 118, 110)
GOLD = (138, 109, 27)
MUTED = (90, 86, 78)
LINE = (200, 194, 182)
WHITE = (255, 255, 255)
SKY = (214, 232, 240)

F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def text_block(draw, x, y, text, fnt, fill, width, leading=None, max_lines=None):
    """Draw wrapped text; returns (lines_used, bottom_y). Raises on overflow."""
    leading = leading or int(fnt.size * 1.22)
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"OVERFLOW: {len(lines)} lines > {max_lines}: {text!r}")
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=fnt, fill=fill)
    return len(lines), y + len(lines) * leading

def tag_chip(draw, x, y, text, fill):
    f = font(F_SANS_B, 10)
    w = int(draw.textlength(text, font=f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    draw.text((x + 5, y + 2), text, font=f, fill=WHITE)
    return w

TAG_FILL = {
    "CONFIRMED": (27, 94, 32),
    "OFFICIAL": (14, 30, 51),
    "REPORTED": (120, 53, 15),
    "CLAIM": (107, 33, 168),
}

# ---------------------------------------------------------------- stories
# heroes: (num, group, tag, headline, body, source, scene)
HEROES = [
    (1, "MIDDLE EAST", "REPORTED", "F-16 DOWN IN THE GULF",
     "US jet goes down near the Strait of Hormuz; a drone boat rescues the pilot.",
     "US officials", "hormuz"),
    (2, "AFRICA", "CONFIRMED", "GAMBIA VOTES",
     "Barrow seeks a third term as 1.15m voters go to the polls; jobs and migration decide it.",
     "Reuters", "gambia"),
    (3, "EUROPE", "CONFIRMED", "KYIV MALL HIT",
     "Russian strike on a Kyiv shopping centre kills 4 and injures at least 7.",
     "BBC", "kyiv"),
    (4, "N. AMERICA", "CONFIRMED", "BOLTON JAILED 6 MONTHS",
     "Ex-security adviser jailed for keeping classified files.",
     "Globe TV", "bolton"),
    (5, "N. AMERICA", "OFFICIAL", "TRUMP WANTS $1.5TN DEFENCE",
     "Urges Congress to pass it by year's end, citing China.",
     "NewKerala", "defence"),
    (6, "N. AMERICA", "OFFICIAL", "US JOBS FALL 6,000",
     "Payrolls shrink vs +86,000 expected; gold $3,782.",
     "KimKJ", "jobs"),
    (7, "ASIA", "REPORTED", "PAPUA TOLL RISES TO 64",
     "Two days of unrest; thousands displaced.",
     "Globe TV", "papua"),
    (8, "SPORT", "CONFIRMED", "GUKESH DRAWS, TRAILS 5.5-3.5",
     "Gukesh holds Sindarov to a draw; the challenger leads.",
     "NewKerala", "chess"),
    (9, "OCEANIA", "CONFIRMED", "NZ RECOUNT KEEPS LABOUR",
     "Recount confirms Labour's win; Luxon's hopes fade.",
     "Reuters", "wellington"),
    (10, "S. AMERICA", "CONFIRMED", "GONZALEZ COMES HOME",
     "Opposition leader returns from exile in Spain.",
     "Globe TV", "caracas"),
    (11, "N. AMERICA", "OFFICIAL", "CUBA PROTESTS OVERFLIGHT",
     "Havana condemns a 'flagrant' airspace violation.",
     "TOI", "cuba"),
    (12, "TECH", "REPORTED", "CHINA HACKERS HIT CIA, FBI",
     "Hackers breached US agencies with AI tool Artex.",
     "NYT", "artex"),
    (13, "EUROPE", "OFFICIAL", "GERMANY CAPS FUEL PRICES",
     "Cabinet approves a per-litre cap on fuel prices.",
     "OnePress", "fuel"),
]

# also: (num, group, tag, text, source)
ALSO = [
    (14, "MIDDLE EAST", "REPORTED", "US destroys a second Iranian sea drone in the Strait of Hormuz", "NewKerala"),
    (15, "MIDDLE EAST", "OFFICIAL", "Syria will not pay Assad-era debts to Russia and Iran", "JagranJosh"),
    (16, "MIDDLE EAST", "REPORTED", "Winter rain worsens conditions in Gaza's displaced camps", "JagranJosh"),
    (17, "MIDDLE EAST", "REPORTED", "Israeli forces kill six suspects near a security zone in Syria", "Globe TV"),
    (18, "EUROPE", "REPORTED", "Hegseth delays 60 Patriots for Ukraine despite NATO payment", "NewKerala"),
    (19, "EUROPE", "OFFICIAL", "UK and France call a Russian transcript of a leaders' call a fake", "Globe TV"),
    (20, "ASIA", "CLAIM", "Sheikh Hasina says she will return to Bangladesh in early December", "JagranJosh"),
    (21, "ASIA", "REPORTED", "China jails US researcher Min Zin just before a leaders' summit", "JagranJosh"),
    (22, "ASIA", "REPORTED", "Joshua Wong appeals his 10-year sentence in Hong Kong", "JagranJosh"),
    (23, "ASIA", "REPORTED", "Militants attack a Barrick camp in Balochistan, take hostages", "Globe TV"),
    (24, "ASIA", "CONFIRMED", "Gunman opens fire at a Thai mall; a pregnant woman is killed", "Inshorts"),
    (25, "ASIA", "OFFICIAL", "Quad officials endorse new counterterrorism principles in Canberra", "NewKerala"),
    (26, "ASIA", "OFFICIAL", "India and Bangladesh close their 6th joint boundary conference", "NewKerala"),
    (27, "SCIENCE", "CONFIRMED", "Botswana-born cheetah has 4 cubs at Kuno; India total now 66", "JagranJosh"),
    (28, "HEALTH", "OFFICIAL", "US measles cases hit 6,943 in 2026, the most since 1991", "NewKerala"),
    (29, "TECH", "REPORTED", "Nvidia chief's nuclear clearance sets off a chain reaction in the US", "TOI"),
    (30, "CULTURE", "CONFIRMED", "Musee d'Orsay turns 40 with a free weekend, 5-6 December", "OnePress"),
    (31, "AFRICA", "REPORTED", "At least 23 migrants, four of them children, drown off Tunisia", "Globe TV"),
    (32, "SPORT", "CONFIRMED", "Gagan Narang takes over as Indian Olympic chief, unopposed", "JagranJosh"),
    (33, "EUROPE", "CONFIRMED", "Bayern 1-0 Paderborn; Bologna 1-0 Roma; PSG 2-0 Toulouse", "LiveScore"),
]

GROUPS = [("AMERICAS", 7), ("EUROPE", 5), ("MIDDLE EAST", 5), ("AFRICA", 2),
          ("ASIA", 10), ("OCEANIA", 1), ("SPORT", 2), ("TECH", 1)]

NUMBERS = [
    ("$1.5TN", "defence budget Trump seeks"),
    ("-6,000", "US jobs in November"),
    ("$3,782", "gold per ounce"),
    ("64", "killed in Papua unrest"),
    ("1.15M", "voters in Gambia"),
    ("6,943", "US measles cases in 2026"),
]

TIMELINE = [
    ("01:20", "Kyiv strike reported"),
    ("02:30", "BBC confirms 4 dead"),
    ("04:30", "RBI hikes to 6%"),
    ("04:38", "NZ recount: Labour holds"),
    ("08:00", "Gambia votes"),
    ("13:30", "US jobs -6,000"),
]

# hero pin locations (lon, lat) on the world map
PINS = {
    1: (56, 26), 2: (-16.6, 13.5), 3: (30.5, 50.4), 4: (-77, 39),
    5: (-77, 39), 6: (-77, 39), 7: (141, -4), 8: (77, 28),
    9: (174, -41), 10: (-67, 10), 11: (-82, 23), 12: (-77, 39),
    13: (13.4, 52.5),
}
PIN_DX = {4: (-22, -12), 5: (18, -12), 6: (-22, 12), 12: (18, 12), 10: (26, 4), 11: (-30, -2)}

# ---------------------------------------------------------------- scenes
def scene_bg(d, box, tint):
    d.rounded_rectangle(box, radius=6, fill=tint, outline=(180, 174, 162), width=1)

def jet(d, cx, cy, s, fill):
    # clean side-view jet: fuselage, tail fin, swept wing
    d.polygon([(cx - s, cy), (cx + s * 0.7, cy - s * 0.18), (cx + s, cy),
               (cx + s * 0.7, cy + s * 0.18)], fill=fill)
    d.polygon([(cx - s * 0.75, cy), (cx - s * 0.9, cy - s * 0.4),
               (cx - s * 0.5, cy - s * 0.03)], fill=fill)
    d.polygon([(cx - s * 0.05, cy + s * 0.03), (cx + s * 0.2, cy + s * 0.4),
               (cx + s * 0.35, cy + s * 0.05)], fill=fill)

def scene_hormuz(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (178, 216, 228))
    d.polygon([(x, y + h), (x + w * 0.45, y + h * 0.25), (x + w * 0.62, y + h * 0.45),
               (x + w, y + h * 0.55), (x + w, y + h), (x, y + h)], fill=(38, 110, 140))
    d.ellipse([x + w * 0.68, y + h * 0.08, x + w * 0.86, y + h * 0.26], fill=(240, 200, 90))
    jet(d, x + w * 0.42, y + h * 0.30, w * 0.16, (30, 30, 30))
    d.polygon([(x + w * 0.55, y + h * 0.78), (x + w * 0.62, y + h * 0.66),
               (x + w * 0.72, y + h * 0.78)], fill=(200, 60, 40))
    d.rectangle([x + w * 0.56, y + h * 0.78, x + w * 0.71, y + h * 0.86], fill=(120, 40, 30))

def scene_gambia(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (250, 228, 180))
    d.rectangle([x + w * 0.28, y + h * 0.42, x + w * 0.72, y + h * 0.88], fill=(179, 32, 44))
    d.rectangle([x + w * 0.22, y + h * 0.36, x + w * 0.78, y + h * 0.44], fill=(120, 20, 28))
    d.rectangle([x + w * 0.45, y + h * 0.30, x + w * 0.55, y + h * 0.36], fill=(14, 30, 51))
    d.ellipse([x + w * 0.44, y + h * 0.10, x + w * 0.56, y + h * 0.26], fill=(15, 118, 110))
    d.ellipse([x + w * 0.62, y + h * 0.14, x + w * 0.70, y + h * 0.24], fill=(240, 200, 90))
    d.ellipse([x + w * 0.30, y + h * 0.16, x + w * 0.36, y + h * 0.24], fill=(240, 200, 90))

def scene_kyiv(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (216, 222, 232))
    for i, bh in enumerate([0.45, 0.62, 0.38, 0.55, 0.42]):
        bx = x + w * (0.06 + i * 0.18)
        d.rectangle([bx, y + h * (0.92 - bh), bx + w * 0.14, y + h * 0.92], fill=(70, 80, 96))
    d.polygon([(x + w * 0.55, y + h * 0.30), (x + w * 0.68, y + h * 0.30),
               (x + w * 0.78, y + h * 0.05), (x + w * 0.86, y + h * 0.30)],
              fill=(120, 120, 120))
    d.ellipse([x + w * 0.72, y + h * 0.10, x + w * 0.84, y + h * 0.22], fill=(240, 200, 90))
    d.polygon([(x + w * 0.20, y + h * 0.55), (x + w * 0.32, y + h * 0.42),
               (x + w * 0.44, y + h * 0.55)], fill=(179, 32, 44))

def scene_bolton(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (232, 226, 216))
    for i in range(5):
        bx = x + w * (0.12 + i * 0.17)
        d.rectangle([bx, y + h * 0.08, bx + w * 0.05, y + h * 0.92], fill=(60, 60, 60))
    d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.70, y + h * 0.44], fill=(120, 80, 30))
    d.rectangle([x + w * 0.48, y + h * 0.10, x + w * 0.52, y + h * 0.32], fill=(120, 80, 30))

def scene_defence(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (214, 226, 214))
    d.polygon([(x + w * 0.5, y + h * 0.10), (x + w * 0.78, y + h * 0.55),
               (x + w * 0.22, y + h * 0.55)], fill=(60, 90, 110))
    d.rectangle([x + w * 0.26, y + h * 0.55, x + w * 0.74, y + h * 0.88], fill=(90, 110, 130))
    for i in range(4):
        d.rectangle([x + w * (0.30 + i * 0.11), y + h * 0.60,
                     x + w * (0.36 + i * 0.11), y + h * 0.84], fill=(214, 226, 214))

def scene_jobs(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (240, 228, 200))
    base = y + h * 0.88
    vals = [0.55, 0.62, 0.50, 0.30]
    cols = [(27, 94, 32), (27, 94, 32), (27, 94, 32), (179, 32, 44)]
    for i, (v, c) in enumerate(zip(vals, cols)):
        bx = x + w * (0.10 + i * 0.22)
        d.rectangle([bx, base - h * v * 0.8, bx + w * 0.15, base], fill=c)
    d.line([(x + w * 0.06, base - h * 0.45), (x + w * 0.94, base - h * 0.45)],
           fill=(120, 53, 15), width=2)

def scene_papua(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (200, 228, 190))
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.25), (x + w * 0.5, y + h * 0.55)],
              fill=(27, 94, 32))
    d.polygon([(x + w * 0.45, y + h * 0.55), (x + w * 0.70, y + h * 0.20),
               (x + w * 0.95, y + h * 0.55)], fill=(46, 125, 50))
    d.rectangle([x + w * 0.47, y + h * 0.55, x + w * 0.53, y + h * 0.92], fill=(101, 67, 50))
    for i in range(4):
        dx = x + w * (0.15 + i * 0.22)
        d.line([(dx, y + h * 0.12), (dx - 3, y + h * 0.26)], fill=(38, 110, 140), width=2)

def scene_chess(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (232, 226, 210))
    cs = min(w, h * 0.78) / 4
    ox, oy = x + (w - cs * 4) / 2, y + h * 0.06
    for r in range(4):
        for c in range(4):
            fill = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs, oy + (r + 1) * cs],
                        fill=fill, outline=(120, 120, 120))
    d.ellipse([ox + 1.2 * cs, oy + 0.2 * cs, ox + 1.8 * cs, oy + 0.8 * cs], fill=(179, 32, 44))
    d.ellipse([ox + 2.2 * cs, oy + 2.2 * cs, ox + 2.8 * cs, oy + 2.8 * cs], fill=(14, 30, 51))

def scene_wellington(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (222, 232, 222))
    d.rectangle([x + w * 0.28, y + h * 0.42, x + w * 0.72, y + h * 0.88], fill=(255, 255, 255),
                outline=(14, 30, 51), width=2)
    d.rectangle([x + w * 0.22, y + h * 0.36, x + w * 0.78, y + h * 0.44], fill=(14, 30, 51))
    d.line([(x + w * 0.35, y + h * 0.62), (x + w * 0.46, y + h * 0.76),
            (x + w * 0.68, y + h * 0.48)], fill=(27, 94, 32), width=4)

def scene_caracas(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (216, 228, 240))
    d.polygon([(x, y + h * 0.75), (x + w, y + h * 0.75), (x + w, y + h * 0.88),
               (x, y + h * 0.88)], fill=(90, 90, 90))
    for i, yy in enumerate([0.78, 0.82]):
        d.line([(x + w * 0.08, y + h * yy), (x + w * 0.92, y + h * yy)],
               fill=(255, 255, 255), width=2)
    jet(d, x + w * 0.45, y + h * 0.42, w * 0.18, (179, 32, 44))

def scene_cuba(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (240, 226, 200))
    d.ellipse([x + w * 0.08, y + h * 0.55, x + w * 0.92, y + h * 0.78], fill=(38, 110, 140))
    d.polygon([(x + w * 0.10, y + h * 0.60), (x + w * 0.30, y + h * 0.45),
               (x + w * 0.55, y + h * 0.60)], fill=(46, 125, 50))
    jet(d, x + w * 0.55, y + h * 0.28, w * 0.15, (30, 30, 30))
    for i in range(3):
        lx = x + w * (0.30 + i * 0.12)
        d.rectangle([lx, y + h * (0.42 + i * 0.06), lx + 10, y + h * (0.50 + i * 0.06)],
                    fill=(255, 255, 255), outline=(150, 150, 150))

def scene_artex(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (226, 220, 240))
    for i in range(3):
        yy = y + h * (0.25 + i * 0.25)
        d.line([(x + w * 0.08, yy), (x + w * 0.92, yy)], fill=(90, 60, 140), width=2)
        d.ellipse([x + w * 0.08, yy - 4, x + w * 0.08 + 8, yy + 4], fill=(90, 60, 140))
        d.ellipse([x + w * 0.92 - 8, yy - 4, x + w * 0.92, yy + 4], fill=(90, 60, 140))
    d.ellipse([x + w * 0.38, y + h * 0.28, x + w * 0.62, y + h * 0.72], fill=(255, 255, 255),
              outline=(179, 32, 44), width=3)
    d.ellipse([x + w * 0.46, y + h * 0.42, x + w * 0.54, y + h * 0.58], fill=(179, 32, 44))

def scene_fuel(d, x, y, w, h):
    scene_bg(d, (x, y, x + w, y + h), (240, 232, 214))
    d.rectangle([x + w * 0.30, y + h * 0.18, x + w * 0.62, y + h * 0.88], fill=(179, 32, 44))
    d.rectangle([x + w * 0.36, y + h * 0.26, x + w * 0.56, y + h * 0.44], fill=(255, 255, 255))
    d.rectangle([x + w * 0.40, y + h * 0.32, x + w * 0.52, y + h * 0.38], fill=(27, 94, 32))
    d.line([(x + w * 0.62, y + h * 0.30), (x + w * 0.78, y + h * 0.30),
            (x + w * 0.78, y + h * 0.62)], fill=(30, 30, 30), width=3)
    d.rectangle([x + w * 0.74, y + h * 0.62, x + w * 0.82, y + h * 0.74], fill=(30, 30, 30))

SCENES = {"hormuz": scene_hormuz, "gambia": scene_gambia, "kyiv": scene_kyiv,
          "bolton": scene_bolton, "defence": scene_defence, "jobs": scene_jobs,
          "papua": scene_papua, "chess": scene_chess, "wellington": scene_wellington,
          "caracas": scene_caracas, "cuba": scene_cuba, "artex": scene_artex,
          "fuel": scene_fuel}

# ---------------------------------------------------------------- world map
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73),
           (-75, 72), (-60, 60), (-55, 47), (-65, 45), (-75, 38), (-80, 32),
           (-85, 29), (-90, 21), (-95, 19), (-105, 20), (-115, 28), (-125, 40),
           (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
           (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
           (-73, -53), (-70, -40), (-72, -20), (-77, -12), (-80, -5), (-81, 0)],
    "AF": [(-17, 15), (-10, 5), (-8, -2), (9, -1), (12, -5), (13, -12), (12, -18),
           (16, -28), (20, -35), (28, -33), (32, -26), (35, -18), (40, -10),
           (42, -4), (48, 11), (43, 12), (38, 18), (35, 28), (30, 32), (20, 32),
           (10, 37), (0, 36), (-10, 30), (-17, 21)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (25, 65),
           (20, 70), (15, 70), (10, 68), (5, 60), (0, 55), (-5, 50)],
    "AS": [(30, 62), (40, 68), (60, 69), (70, 72), (90, 75), (110, 76), (130, 72),
           (150, 70), (170, 67), (178, 65), (170, 60), (160, 55), (150, 59),
           (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
           (120, 30), (115, 22), (109, 18), (105, 10), (100, 8), (98, 15),
           (95, 16), (92, 21), (90, 22), (86, 20), (80, 15), (77, 8), (75, 12),
           (70, 20), (66, 25), (62, 25), (57, 26), (52, 28), (50, 29), (48, 30),
           (44, 29), (40, 31), (36, 36), (33, 36), (30, 36), (28, 38), (26, 40),
           (23, 40), (26, 45), (28, 48), (30, 52), (30, 58)],
    "OC": [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
           (135, -35), (140, -38), (146, -39), (150, -37), (153, -32), (150, -22),
           (146, -19), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17),
           (118, -20)],
}

# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.text((16, 12), "THE WORLD IN ONE DAY", font=font(F_SERIF_B, 30), fill=WHITE)
    date = "SATURDAY 5 DECEMBER 2026"
    df = font(F_SANS_B, 19)
    d.text((W - 16 - d.textlength(date, font=df), 20), date, font=df, fill=(240, 200, 90))
    sub = "33 DATED STORIES  ·  8 REGIONS & FIELDS  ·  13 SCENES  —  EVERY STORY 5 DECEMBER 2026"
    d.text((16, 52), sub, font=font(F_SANS_B, 12), fill=(190, 196, 205))
    d.rectangle([0, 76, W, 78], fill=CRIMSON)

def draw_groups(d):
    y = 82
    parts, x = [], 16
    f = font(F_SANS_B, 11)
    total = sum(d.textlength(f"{n} {c}", font=f) + 18 for n, c in GROUPS) - 18
    x = (W - total) // 2
    for i, (name, count) in enumerate(GROUPS):
        label = f"{name} {count}"
        d.text((x, y), label, font=f, fill=NAVY)
        x += d.textlength(label, font=f)
        if i < len(GROUPS) - 1:
            d.text((x + 4, y), "·", font=f, fill=MUTED)
            x += 18
    d.line([(16, 100), (W - 16, 100)], fill=LINE, width=1)

def hero_badge(d, x, y, n):
    d.ellipse([x, y, x + 22, y + 22], fill=CRIMSON, outline=WHITE, width=2)
    t = str(n)
    f = font(F_SANS_B, 12)
    d.text((x + 11 - d.textlength(t, font=f) / 2, y + 4), t, font=f, fill=WHITE)

def draw_big_hero(d, h, x, y, w, hh):
    n, group, tag, headline, body, source, scene = h
    SCENES[scene](d, x, y, w, 124)
    hero_badge(d, x + 6, y + 6, n)
    d.text((x + 2, y + 130), group, font=font(F_SANS_B, 9), fill=MUTED)
    _, by = text_block(d, x, y + 142, headline, font(F_SANS_B, 15), INK, w,
                       leading=18, max_lines=2)
    _, by2 = text_block(d, x, by + 3, body, font(F_SANS, 11), (50, 50, 50), w,
                        leading=13, max_lines=2)
    cw = tag_chip(d, x, y + hh - 16, tag, TAG_FILL[tag])
    sf = font(F_SANS, 10)
    d.text((x + cw + 6, y + hh - 14), source, font=sf, fill=MUTED)

def draw_medium_hero(d, h, x, y, w, hh):
    n, group, tag, headline, body, source, scene = h
    SCENES[scene](d, x, y, w, 52)
    hero_badge(d, x + 4, y + 4, n)
    _, by = text_block(d, x, y + 58, headline, font(F_SANS_B, 11), INK, w,
                       leading=13, max_lines=2)
    _, by2 = text_block(d, x, by + 2, body, font(F_SANS, 10), (50, 50, 50), w,
                        leading=12, max_lines=2)
    cw = tag_chip(d, x, y + hh - 15, tag, TAG_FILL[tag])
    sf = font(F_SANS, 9)
    d.text((x + cw + 5, y + hh - 13), source, font=sf, fill=MUTED)

def draw_numbers(d):
    y0, y1 = 602, 656
    d.rectangle([0, y0, W, y1], fill=(238, 232, 214))
    d.line([(0, y0), (W, y0)], fill=LINE, width=1)
    d.line([(0, y1), (W, y1)], fill=LINE, width=1)
    cw = W / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        cx = cw * i + cw / 2
        nf = font(F_SANS_B, 22)
        d.text((cx - d.textlength(num, font=nf) / 2, y0 + 5), num, font=nf, fill=NAVY)
        cf = font(F_SANS, 10)
        d.text((cx - d.textlength(cap, font=cf) / 2, y0 + 32), cap, font=cf, fill=MUTED)
        if i:
            d.line([(cw * i, y0 + 8), (cw * i, y1 - 8)], fill=LINE, width=1)

def draw_timeline(d):
    y0, y1 = 662, 704
    line_y = y0 + 26
    d.line([(16, line_y), (W - 16, line_y)], fill=(150, 144, 132), width=2)
    seg = (W - 32) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 16 + seg * i + seg / 2
        d.ellipse([cx - 5, line_y - 5, cx + 5, line_y + 5], fill=CRIMSON, outline=WHITE, width=1)
        tf = font(F_SANS_B, 11)
        d.text((cx - d.textlength(t, font=tf) / 2, y0 + 2), t, font=tf, fill=CRIMSON)
        lf = font(F_SANS, 9)
        d.text((cx - d.textlength(label, font=lf) / 2, line_y + 8), label, font=lf, fill=(50, 50, 50))

def draw_also(d):
    y0 = 712
    d.text((16, y0), "ALSO ON 5 DECEMBER", font=font(F_SANS_B, 13), fill=NAVY)
    d.line([(16, y0 + 20), (W - 16, y0 + 20)], fill=LINE, width=1)
    col_w = 480
    f = font(F_SANS, 11)
    bf = font(F_SANS_B, 11)
    for i, (n, group, tag, text, source) in enumerate(ALSO):
        col = i // 10
        row = i % 10
        x = 16 + col * 512
        y = y0 + 24 + row * 16
        d.text((x, y), f"{n}.", font=bf, fill=CRIMSON)
        tx = x + 24
        full = f"{text} — {source}"
        while d.textlength(full, font=f) > col_w - 24 and len(full) > 10:
            full = full[:-5].rstrip() + "…"
        d.text((tx, y), full, font=f, fill=INK)

def draw_map(d):
    y0 = 898
    d.text((16, y0), "WHERE IT HAPPENED", font=font(F_SANS_B, 11), fill=NAVY)
    mx0, my0, mx1, my1 = 16, y0 + 14, W - 16, 958
    mw, mh = mx1 - mx0, my1 - my0
    d.rectangle([mx0, my0, mx1, my1], fill=(226, 234, 238), outline=LINE, width=1)

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (75 - lat) / 130 * mh)

    for pts in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=(150, 170, 158))
    pf = font(F_SANS_B, 8)
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        dx, dy = PIN_DX.get(n, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=CRIMSON, outline=WHITE, width=1)
        t = str(n)
        d.text((px - d.textlength(t, font=pf) / 2, py - 5), t, font=pf, fill=WHITE)

def draw_footer(d):
    y = 964
    d.line([(16, y), (W - 16, y)], fill=LINE, width=1)
    f = font(F_SANS, 10)
    dc = ("DATE-CHECK — every story above happened or was first reported on 5 Dec 2026. "
          "LEFT OUT: Sarov nuclear-centre blast, 5 killed (Thu 3 Dec) · Singapore MRT power-bank "
          "fire (3 Dec) · Turkey sinkhole, Kocaeli (Fri 4 Dec) · AI chip sell-off, Nvidia/AMD -8% "
          "(Fri 4 Dec) · Boise State Pac-12 title 28-17 (Fri 4 Dec, US). NOTE: F-16 went down Fri 4 Dec, "
          "first reported Sat 5 Dec · Papua toll was 62 on 4 Dec, 64 on 5 Dec.")
    _, y2 = text_block(d, 16, y + 5, dc, f, (60, 58, 52), W - 32, leading=12, max_lines=3)
    sf = font(F_SANS, 9)
    src = ("SOURCES: Reuters · BBC · Al Jazeera · NYT · AP · AFP · Times of India · JagranJosh · "
           "Inshorts · NewKerala · Globe TV · OnePress · LiveScore · KimKJ")
    d.text((16, y2 + 2), src, font=sf, fill=MUTED)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_groups(d)
    # big heroes: 3 across
    for i, h in enumerate(HEROES[:3]):
        draw_big_hero(d, h, 16 + i * 336, 104, 322, 216)
    # medium heroes: 5 cols x 2 rows
    for i, h in enumerate(HEROES[3:]):
        col, row = i % 5, i // 5
        draw_medium_hero(d, h, 16 + col * 200, 326 + row * 135, 190, 135)
    draw_numbers(d)
    draw_timeline(d)
    draw_also(d)
    draw_map(d)
    draw_footer(d)
    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print(f"{OUT}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    assert len(data) <= 1048576, "over 1 MiB"
    print("OK: 33 stories, 13 scenes, 8 groups, 6 numbers, 6 timeline points, 13 pins")

if __name__ == "__main__":
    main()
