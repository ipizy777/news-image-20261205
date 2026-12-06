#!/usr/bin/env python3
"""Draw the news-image-20261205 v2 poster: 'The World in One Day'.

30 dated stories (13 illustrated heroes + 17 ALSO), 6 continents,
6 day-in-numbers, 6-point UTC timeline, world map with 13 numbered pins,
date-check footer. Every story verified against 5 Dec 2026 reporting;
nothing in it happened or was first reported on another day.
Pure Pillow; no network. Output: entry.png 1024x1024, <= 1 MiB.
"""
import hashlib
import math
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


# ------------------------------------------------------------------ helpers
def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = (int(v) for v in box)
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def burst(d, cx, cy, r, color, spikes=8):
    pts = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def flame(d, cx, base, w, h, color):
    d.polygon([(cx - w / 2, base), (cx - w * 0.28, base - h * 0.55),
               (cx - w * 0.08, base - h * 0.35), (cx + w * 0.05, base - h),
               (cx + w * 0.22, base - h * 0.45), (cx + w / 2, base)],
              fill=color)


def skyline(d, x, base_y, w, heights, color, win_color=None, win_rows=2):
    n = len(heights)
    bw = w / n
    for i, hf in enumerate(heights):
        bx = x + i * bw
        top = base_y - hf
        d.rectangle([bx + 1, top, bx + bw - 1, base_y], fill=color)
        if win_color:
            for r in range(win_rows):
                wy = top + 6 + r * 10
                if wy < base_y - 5:
                    for c in range(2):
                        wx = bx + 4 + c * (bw / 2 - 2)
                        d.rectangle([wx, wy, wx + 3, wy + 4], fill=win_color)


# ------------------------------------------------------------------ scenes
# Every scene draws inside (x, y, w, h) with relative coordinates so the
# same scene works at big-hero and medium-hero sizes.

def scene_ukraine(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (10, 16, 40), (44, 54, 88))
    for fx, fy in [(0.08, 0.12), (0.22, 0.08), (0.45, 0.15), (0.72, 0.07),
                   (0.88, 0.18), (0.60, 0.10), (0.33, 0.20)]:
        d.ellipse([x + fx * w - 1, y + fy * h - 1, x + fx * w + 1, y + fy * h + 1],
                  fill=(230, 230, 240))
    d.ellipse([x + w * 0.84, y + h * 0.06, x + w * 0.93, y + h * 0.15],
              fill=(240, 238, 220))
    # missile trails
    d.line([(x + w * 0.18, y + h * 0.05), (x + w * 0.30, y + h * 0.55)],
           fill=(255, 180, 80), width=2)
    d.line([(x + w * 0.55, y + h * 0.02), (x + w * 0.62, y + h * 0.50)],
           fill=(255, 200, 120), width=2)
    d.ellipse([x + w * 0.29, y + h * 0.52, x + w * 0.32, y + h * 0.55],
              fill=(255, 220, 140))
    # city skyline with lit windows
    base = y + h
    heights = [h * 0.38, h * 0.55, h * 0.42, h * 0.62, h * 0.48, h * 0.36]
    skyline(d, x, base, w, heights, (18, 20, 34), (250, 200, 90), 3)
    # explosions + smoke
    burst(d, x + w * 0.62, y + h * 0.52, w * 0.055, (255, 140, 40))
    burst(d, x + w * 0.62, y + h * 0.52, w * 0.03, (255, 220, 90))
    burst(d, x + w * 0.30, y + h * 0.58, w * 0.04, (255, 160, 60))
    for fx, fy, fr in [(0.60, 0.40, 0.05), (0.66, 0.36, 0.04), (0.28, 0.46, 0.035)]:
        d.ellipse([x + fx * w - fr * w, y + fy * h - fr * w,
                   x + fx * w + fr * w, y + fy * h + fr * w], fill=(120, 120, 130))


def scene_forthood(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (74, 52, 92), (206, 122, 72))
    d.ellipse([x + w * 0.78, y + h * 0.42, x + w * 0.92, y + h * 0.56],
              fill=(255, 190, 110))
    # prison block
    d.rectangle([x + w * 0.10, y + h * 0.48, x + w * 0.72, y + h * 0.92],
                fill=(96, 96, 104))
    d.rectangle([x + w * 0.10, y + h * 0.42, x + w * 0.72, y + h * 0.50],
                fill=(70, 70, 78))
    for i in range(5):
        wx = x + w * (0.16 + i * 0.11)
        d.rectangle([wx, y + h * 0.56, wx + w * 0.03, y + h * 0.72],
                    fill=(30, 30, 36))
        d.line([(wx + w * 0.015, y + h * 0.56), (wx + w * 0.015, y + h * 0.72)],
               fill=(120, 120, 130), width=1)
    # watchtower
    d.rectangle([x + w * 0.76, y + h * 0.30, x + w * 0.79, y + h * 0.92],
                fill=(70, 70, 78))
    d.rectangle([x + w * 0.72, y + h * 0.22, x + w * 0.83, y + h * 0.32],
                fill=(52, 52, 60))
    d.rectangle([x + w * 0.71, y + h * 0.18, x + w * 0.84, y + h * 0.23],
                fill=(40, 40, 48))
    # flagpole + US flag
    d.line([(x + w * 0.06, y + h * 0.10), (x + w * 0.06, y + h * 0.92)],
           fill=(40, 40, 44), width=2)
    fx0, fy0 = x + w * 0.06, y + h * 0.12
    fw, fh = w * 0.20, h * 0.22
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=(255, 255, 255))
    for s in range(3):
        d.rectangle([fx0, fy0 + s * fh / 3, fx0 + fw, fy0 + (s + 0.5) * fh / 3],
                    fill=(179, 32, 44))
    d.rectangle([fx0, fy0, fx0 + fw * 0.45, fy0 + fh * 0.55], fill=(20, 40, 90))
    for dx, dy in [(0.1, 0.12), (0.28, 0.12), (0.1, 0.32), (0.28, 0.32)]:
        d.ellipse([fx0 + dx * fw - 1, fy0 + dy * fh - 1,
                   fx0 + dx * fw + 1, fy0 + dy * fh + 1], fill=WHITE)
    # fence
    for i in range(6):
        px = x + w * (0.05 + i * 0.18)
        d.line([(px, y + h * 0.86), (px, y + h * 0.98)], fill=(50, 50, 54), width=2)
    d.line([(x, y + h * 0.88), (x + w, y + h * 0.88)], fill=(50, 50, 54), width=1)


def scene_rekodiq(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (252, 222, 170), (232, 172, 110))
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.92, y + h * 0.20],
              fill=(255, 214, 130))
    # dunes
    d.polygon([(x, y + h * 0.78), (x + w * 0.30, y + h * 0.58),
               (x + w * 0.60, y + h * 0.78), (x + w, y + h * 0.66),
               (x + w, y + h), (x, y + h)], fill=(214, 164, 96))
    d.polygon([(x, y + h * 0.88), (x + w * 0.40, y + h * 0.72),
               (x + w * 0.75, y + h * 0.88), (x + w, y + h * 0.80),
               (x + w, y + h), (x, y + h)], fill=(196, 142, 78))
    # mine headframe
    hx = x + w * 0.30
    d.line([(hx - w * 0.09, y + h * 0.92), (hx, y + h * 0.30)], fill=(60, 48, 40), width=3)
    d.line([(hx + w * 0.09, y + h * 0.92), (hx, y + h * 0.30)], fill=(60, 48, 40), width=3)
    d.line([(hx - w * 0.06, y + h * 0.62), (hx + w * 0.06, y + h * 0.62)],
           fill=(60, 48, 40), width=2)
    d.ellipse([hx - w * 0.025, y + h * 0.26, hx + w * 0.025, y + h * 0.31],
              fill=(40, 32, 26))
    # conveyor
    d.line([(hx + w * 0.02, y + h * 0.55), (x + w * 0.85, y + h * 0.80)],
           fill=(70, 56, 44), width=3)
    # truck
    tx, ty = x + w * 0.68, y + h * 0.80
    d.rectangle([tx, ty, tx + w * 0.16, ty + h * 0.09], fill=(120, 80, 40))
    d.rectangle([tx + w * 0.11, ty - h * 0.06, tx + w * 0.16, ty], fill=(120, 80, 40))
    for wx in (0.03, 0.12):
        d.ellipse([tx + wx * w, ty + h * 0.08, tx + (wx + 0.03) * w, ty + h * 0.11],
                  fill=(30, 30, 30))
    # rocks
    for fx, fy in [(0.55, 0.90), (0.60, 0.93), (0.15, 0.95)]:
        d.polygon([(x + fx * w, y + fy * h), (x + (fx + 0.03) * w, y + (fy - 0.04) * h),
                   (x + (fx + 0.06) * w, y + fy * h)], fill=(140, 110, 80))


def scene_gambia(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (252, 232, 186), (240, 200, 130))
    d.ellipse([x + w * 0.06, y + h * 0.06, x + w * 0.18, y + h * 0.18],
              fill=(255, 206, 90))
    # acacia tree
    d.rectangle([x + w * 0.84, y + h * 0.42, x + w * 0.87, y + h * 0.90],
                fill=(101, 67, 50))
    d.ellipse([x + w * 0.74, y + h * 0.30, x + w * 0.97, y + h * 0.46],
              fill=(46, 125, 50))
    # ballot box
    d.rectangle([x + w * 0.30, y + h * 0.46, x + w * 0.66, y + h * 0.90],
                fill=(179, 32, 44))
    d.rectangle([x + w * 0.26, y + h * 0.40, x + w * 0.70, y + h * 0.48],
                fill=(120, 20, 28))
    d.rectangle([x + w * 0.44, y + h * 0.43, x + w * 0.52, y + h * 0.45],
                fill=(20, 20, 20))
    d.rectangle([x + w * 0.45, y + h * 0.28, x + w * 0.51, y + h * 0.42],
                fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([(x + w * 0.465, y + h * 0.31), (x + w * 0.475, y + h * 0.35),
            (x + w * 0.495, y + h * 0.30)], fill=(27, 94, 32), width=2)
    # drum
    d.ellipse([x + w * 0.08, y + h * 0.62, x + w * 0.24, y + h * 0.70],
              fill=(220, 200, 160))
    d.rectangle([x + w * 0.08, y + h * 0.66, x + w * 0.24, y + h * 0.92],
                fill=(15, 118, 110))
    d.line([(x + w * 0.08, y + h * 0.78), (x + w * 0.24, y + h * 0.72)],
           fill=(200, 180, 140), width=1)
    d.line([(x + w * 0.08, y + h * 0.86), (x + w * 0.24, y + h * 0.80)],
           fill=(200, 180, 140), width=1)
    # marbles
    for fx, fy, fc in [(0.72, 0.86, (15, 118, 110)), (0.78, 0.90, (240, 200, 90)),
                       (0.70, 0.93, (179, 32, 44))]:
        d.ellipse([x + fx * w, y + fy * h, x + (fx + 0.05) * w, y + (fy + 0.05) * h],
                  fill=fc)


def scene_gaza(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (118, 140, 162), (172, 182, 192))
    for fx, fy, fw in [(0.10, 0.05, 0.30), (0.50, 0.02, 0.34), (0.78, 0.08, 0.24)]:
        d.ellipse([x + fx * w, y + fy * h, x + (fx + fw) * w, y + (fy + 0.14) * h],
                  fill=(88, 100, 116))
    # rain
    for i in range(14):
        fx = 0.04 + i * 0.07
        fy = 0.16 + (i % 4) * 0.10
        d.line([(x + fx * w, y + fy * h), (x + (fx - 0.02) * w, y + (fy + 0.07) * h)],
               fill=(200, 216, 230), width=1)
    # tents
    for fx, fw, fc in [(0.08, 0.26, (240, 240, 236)), (0.38, 0.30, (226, 226, 220)),
                       (0.70, 0.24, (240, 240, 236))]:
        d.polygon([(x + fx * w, y + h * 0.92), (x + (fx + fw / 2) * w, y + h * 0.52),
                   (x + (fx + fw) * w, y + h * 0.92)], fill=fc, outline=(120, 120, 120))
        d.line([(x + (fx + fw / 2) * w, y + h * 0.52), (x + (fx + fw / 2) * w, y + h * 0.40)],
               fill=(90, 90, 90), width=2)
        d.line([(x + (fx + fw / 2) * w, y + h * 0.62), (x + (fx - 0.04) * w, y + h * 0.92)],
               fill=(150, 150, 150), width=1)
        d.line([(x + (fx + fw / 2) * w, y + h * 0.62), (x + (fx + fw + 0.04) * w, y + h * 0.92)],
               fill=(150, 150, 150), width=1)
    # puddles
    for fx, fy, fw in [(0.16, 0.94, 0.20), (0.55, 0.95, 0.24), (0.82, 0.94, 0.14)]:
        d.ellipse([x + fx * w, y + fy * h, x + (fx + fw) * w, y + (fy + 0.04) * h],
                  fill=(90, 130, 170))


def scene_riyadh(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (8, 20, 45), (34, 50, 86))
    for fx, fy in [(0.10, 0.10), (0.30, 0.06), (0.52, 0.12), (0.80, 0.08), (0.92, 0.20)]:
        d.ellipse([x + fx * w - 1, y + fy * h - 1, x + fx * w + 1, y + fy * h + 1],
                  fill=(230, 230, 240))
    # intercept burst + contrail
    bx, by = x + w * 0.55, y + h * 0.28
    d.line([(x + w * 0.10, y + h * 0.04), (bx, by)], fill=(255, 255, 255), width=2)
    d.line([(x + w * 0.92, y + h * 0.10), (bx, by)], fill=(255, 200, 120), width=2)
    burst(d, bx, by, w * 0.06, (255, 150, 50))
    burst(d, bx, by, w * 0.032, (255, 225, 130))
    d.ellipse([bx - w * 0.02, by + h * 0.10, bx + w * 0.03, by + h * 0.22],
              fill=(150, 150, 160))
    # skyline with tall tower
    base = y + h
    heights = [h * 0.30, h * 0.42, h * 0.34, h * 0.58, h * 0.40, h * 0.28]
    skyline(d, x, base, w, heights, (16, 20, 36), (250, 200, 90), 3)
    # tower arch
    tx = x + w * 0.52
    d.polygon([(tx, y + h * 0.42), (tx + w * 0.10, y + h * 0.42),
               (tx + w * 0.05, y + h * 0.30)], fill=(16, 20, 36))


def scene_tankers(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h * 0.42), (198, 220, 230), (168, 198, 210))
    vgrad(d, (x, y + h * 0.42, x + w, y + h), (32, 92, 112), (18, 58, 78))
    d.ellipse([x + w * 0.82, y + h * 0.10, x + w * 0.93, y + h * 0.21],
              fill=(250, 220, 160))
    # tankers
    for fx, fw, fire in [(0.06, 0.34, True), (0.46, 0.30, True), (0.78, 0.20, False)]:
        hx, hy = x + fx * w, y + h * 0.62
        d.rectangle([hx, hy, hx + fw * w, hy + h * 0.10], fill=(24, 28, 34))
        d.polygon([(hx + fw * w, hy), (hx + (fw + 0.04) * w, hy + h * 0.05),
                   (hx + fw * w, hy + h * 0.10)], fill=(24, 28, 34))
        d.rectangle([hx + fw * w * 0.55, hy - h * 0.10, hx + fw * w * 0.68, hy],
                    fill=(24, 28, 34))
        d.rectangle([hx + fw * w * 0.55, hy - h * 0.14, hx + fw * w * 0.68, hy - h * 0.10],
                    fill=(179, 32, 44))
        if fire:
            flame(d, hx + fw * w * 0.30, hy, w * 0.10, h * 0.26, (255, 140, 40))
            flame(d, hx + fw * w * 0.30, hy, w * 0.05, h * 0.15, (255, 220, 90))
            d.ellipse([hx + fw * w * 0.22, hy - h * 0.34, hx + fw * w * 0.40, hy - h * 0.20],
                      fill=(120, 120, 130))
            d.ellipse([hx + fw * w * 0.28, hy - h * 0.44, hx + fw * w * 0.40, hy - h * 0.34],
                      fill=(140, 140, 150))
    # waves
    for fx, fy in [(0.10, 0.82), (0.35, 0.88), (0.60, 0.84), (0.85, 0.90)]:
        d.line([(x + fx * w, y + fy * h), (x + (fx + 0.08) * w, y + fy * h)],
               fill=(200, 225, 235), width=2)


def scene_doha(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (62, 42, 92), (224, 142, 92))
    d.ellipse([x + w * 0.84, y + h * 0.06, x + w * 0.93, y + h * 0.15],
              fill=(250, 220, 140))
    d.ellipse([x + w * 0.86, y + h * 0.04, x + w * 0.95, y + h * 0.13],
              fill=(62, 42, 92))
    # West Bay towers
    base = y + h
    heights = [h * 0.44, h * 0.60, h * 0.50, h * 0.66, h * 0.46, h * 0.38]
    skyline(d, x, base, w, heights, (40, 34, 66), (250, 200, 90), 3)
    # twisted tower
    tx = x + w * 0.52
    d.polygon([(tx, y + h * 0.34), (tx + w * 0.09, y + h * 0.40),
               (tx + w * 0.07, y + h), (tx - w * 0.02, y + h)], fill=(30, 26, 54))
    # flags row
    for i, fc in enumerate([(179, 32, 44), (255, 255, 255), (15, 118, 110),
                            (240, 200, 90), (179, 32, 44), (255, 255, 255)]):
        px = x + w * (0.08 + i * 0.15)
        d.line([(px, y + h * 0.82), (px, y + h * 0.98)], fill=(60, 60, 60), width=1)
        d.polygon([(px, y + h * 0.82), (px + w * 0.07, y + h * 0.85),
                   (px, y + h * 0.88)], fill=fc)


def scene_machado(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h * 0.55), (232, 214, 178), (206, 178, 138))
    # hills
    d.polygon([(x, y + h * 0.55), (x + w * 0.25, y + h * 0.32),
               (x + w * 0.50, y + h * 0.55)], fill=(120, 140, 90))
    d.polygon([(x + w * 0.45, y + h * 0.55), (x + w * 0.70, y + h * 0.28),
               (x + w, y + h * 0.55)], fill=(100, 125, 80))
    # road
    d.polygon([(x, y + h * 0.62), (x + w, y + h * 0.62), (x + w, y + h),
               (x, y + h)], fill=(96, 96, 100))
    for i in range(4):
        dx = x + w * (0.08 + i * 0.24)
        d.line([(dx, y + h * 0.80), (dx + w * 0.08, y + h * 0.80)],
               fill=(255, 255, 255), width=2)
    # convoy cars
    for fx, fc in [(0.30, (20, 40, 90)), (0.58, (120, 20, 28))]:
        cx = x + fx * w
        d.rectangle([cx, y + h * 0.64, cx + w * 0.20, y + h * 0.76], fill=fc)
        d.rectangle([cx + w * 0.03, y + h * 0.59, cx + w * 0.17, y + h * 0.65],
                    fill=fc)
        d.rectangle([cx + w * 0.05, y + h * 0.60, cx + w * 0.15, y + h * 0.64],
                    fill=(200, 225, 240))
        for wx in (0.03, 0.14):
            d.ellipse([cx + wx * w, y + h * 0.75, cx + (wx + 0.035) * w, y + h * 0.79],
                      fill=(20, 20, 20))
    # crowd + stones
    for i, fx in enumerate([0.06, 0.12, 0.18, 0.90, 0.95]):
        d.ellipse([x + fx * w, y + h * (0.52 + (i % 2) * 0.04),
                   x + (fx + 0.03) * w, y + h * (0.56 + (i % 2) * 0.04)],
                  fill=(40, 32, 28))
        d.rectangle([x + (fx - 0.005) * w, y + h * (0.56 + (i % 2) * 0.04),
                     x + (fx + 0.035) * w, y + h * 0.64], fill=(90, 70, 60))
    for fx, fy in [(0.24, 0.42), (0.40, 0.36), (0.82, 0.44)]:
        d.polygon([(x + fx * w, y + fy * h), (x + (fx + 0.02) * w, y + (fy - 0.03) * h),
                   (x + (fx + 0.04) * w, y + fy * h)], fill=(120, 120, 125))


def scene_hadjar(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h * 0.45), (150, 195, 230), (210, 230, 240))
    d.polygon([(x, y + h * 0.45), (x + w, y + h * 0.45), (x + w, y + h), (x, y + h)],
              fill=(70, 70, 74))
    # kerb
    for i in range(8):
        kx = x + i * w / 8
        d.rectangle([kx, y + h * 0.45, kx + w / 8, y + h * 0.52],
                    fill=(179, 32, 44) if i % 2 == 0 else WHITE)
    d.line([(x, y + h * 0.72), (x + w, y + h * 0.72)], fill=(255, 255, 255), width=2)
    # speed lines
    for fy in (0.60, 0.66, 0.72):
        d.line([(x + w * 0.04, y + h * fy), (x + w * 0.30, y + h * fy)],
               fill=(200, 200, 205), width=2)
    # F1 car
    cx, cy = x + w * 0.55, y + h * 0.62
    cw, ch = w * 0.34, h * 0.10
    d.rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2],
                fill=(20, 40, 120))
    d.rectangle([cx - cw / 2 - w * 0.04, cy - ch * 0.3, cx - cw / 2, cy + ch * 0.3],
                fill=(20, 40, 120))
    d.rectangle([cx + cw / 2, cy - ch * 0.3, cx + cw / 2 + w * 0.04, cy + ch * 0.3],
                fill=(20, 40, 120))
    d.ellipse([cx - w * 0.01, cy - h * 0.06, cx + w * 0.01, cy - h * 0.02],
              fill=(255, 200, 60))
    for wx, wy in [(-0.30, 0.10), (0.26, 0.10), (-0.30, -0.10), (0.26, -0.10)]:
        d.ellipse([cx + wx * w - w * 0.035, cy + wy * h - h * 0.05,
                   cx + wx * w + w * 0.035, cy + wy * h + h * 0.05], fill=(15, 15, 15))
    # chequered flag
    fx0, fy0 = x + w * 0.84, y + h * 0.06
    fs = w * 0.035
    for r in range(3):
        for c in range(4):
            d.rectangle([fx0 + c * fs, fy0 + r * fs, fx0 + (c + 1) * fs,
                         fy0 + (r + 1) * fs],
                        fill=(20, 20, 20) if (r + c) % 2 == 0 else WHITE)
    d.line([(fx0, fy0), (fx0, fy0 + h * 0.30)], fill=(60, 60, 60), width=2)


def scene_chelsea(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (36, 150, 78), (20, 110, 56))
    # stands
    d.rectangle([x, y, x + w, y + h * 0.34], fill=(30, 34, 48))
    for i in range(24):
        fx = 0.03 + (i % 12) * 0.08
        fy = 0.06 + (i // 12) * 0.14
        d.ellipse([x + fx * w, y + fy * h, x + (fx + 0.02) * w, y + (fy + 0.04) * h],
                  fill=[(255, 255, 255), (240, 200, 90), (179, 32, 44)][i % 3])
    # floodlight pylons
    for fx in (0.10, 0.90):
        px = x + fx * w
        d.line([(px, y + h * 0.30), (px, y + h * 0.02)], fill=(200, 200, 200), width=2)
        d.ellipse([px - w * 0.03, y + h * 0.01, px + w * 0.03, y + h * 0.06],
                  fill=(255, 240, 180))
        d.polygon([(px - w * 0.02, y + h * 0.06), (px + w * 0.02, y + h * 0.06),
                   (px + w * 0.22, y + h * 0.42), (px - w * 0.22, y + h * 0.42)],
                  fill=(255, 244, 200))
    # goal
    gx, gy = x + w * 0.62, y + h * 0.44
    d.line([(gx, gy), (gx, gy + h * 0.24)], fill=WHITE, width=3)
    d.line([(gx + w * 0.26, gy), (gx + w * 0.26, gy + h * 0.24)], fill=WHITE, width=3)
    d.line([(gx, gy), (gx + w * 0.26, gy)], fill=WHITE, width=3)
    for i in range(3):
        d.line([(gx + w * 0.06 * i, gy + h * 0.06), (gx + w * 0.06 * i, gy + h * 0.24)],
               fill=(220, 220, 220), width=1)
    # pitch lines
    d.ellipse([x + w * 0.30, y + h * 0.62, x + w * 0.52, y + h * 0.86],
              outline=WHITE, width=2)
    # ball
    bx, by = x + w * 0.40, y + h * 0.72
    d.ellipse([bx - w * 0.035, by - h * 0.07, bx + w * 0.035, by + h * 0.07],
              fill=WHITE, outline=(60, 60, 60))
    d.polygon([(bx, by - h * 0.03), (bx + w * 0.015, by), (bx, by + h * 0.03),
               (bx - w * 0.015, by)], fill=(20, 20, 20))


def scene_spicejet(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h * 0.70), (140, 190, 230), (222, 236, 245))
    for fx, fy, fw in [(0.08, 0.10, 0.26), (0.60, 0.06, 0.30), (0.82, 0.22, 0.18)]:
        d.ellipse([x + fx * w, y + fy * h, x + (fx + fw) * w, y + (fy + 0.12) * h],
                  fill=(255, 255, 255))
    # tarmac
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(110, 110, 116))
    d.line([(x, y + h * 0.86), (x + w, y + h * 0.86)], fill=(255, 255, 255), width=2)
    # plane
    px, py = x + w * 0.10, y + h * 0.42
    pw, ph = w * 0.72, h * 0.16
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=ph / 2, fill=WHITE)
    d.polygon([(px + pw * 0.92, py), (px + pw, py + ph * 0.2), (px + pw, py + ph)],
              fill=(179, 32, 44))
    d.rectangle([px + pw * 0.88, py - h * 0.16, px + pw * 0.94, py + ph * 0.4],
                fill=(179, 32, 44))
    d.rectangle([px + pw * 0.10, py + ph * 0.62, px + pw * 0.92, py + ph * 0.78],
                fill=(179, 32, 44))
    for i in range(7):
        wx = px + pw * (0.16 + i * 0.09)
        d.rectangle([wx, py + ph * 0.28, wx + w * 0.02, py + ph * 0.48],
                    fill=(30, 50, 80))
    d.polygon([(px + pw * 0.42, py + ph * 0.5), (px + pw * 0.58, py + ph * 0.5),
               (px + pw * 0.66, py + h * 0.28), (px + pw * 0.50, py + h * 0.28)],
              fill=(200, 210, 220))
    # windsock + cones
    wx = x + w * 0.88
    d.line([(wx, y + h * 0.72), (wx, y + h * 0.98)], fill=(60, 60, 60), width=2)
    d.polygon([(wx, y + h * 0.72), (wx + w * 0.08, y + h * 0.75),
               (wx, y + h * 0.79)], fill=(255, 140, 40))
    for cx in (0.04, 0.16):
        d.polygon([(x + cx * w, y + h * 0.98), (x + (cx + 0.02) * w, y + h * 0.86),
                   (x + (cx + 0.04) * w, y + h * 0.98)], fill=(255, 140, 40))


def scene_nz(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (236, 241, 236), (214, 226, 214))
    # ballot papers
    for i, (fx, fy, rot) in enumerate([(0.10, 0.18, 0), (0.38, 0.12, 0), (0.64, 0.22, 0)]):
        px, py = x + fx * w, y + fy * h
        pw, ph = w * 0.28, h * 0.62
        d.rectangle([px, py, px + pw, py + ph], fill=WHITE, outline=(150, 150, 150))
        for r in range(3):
            d.line([(px + pw * 0.12, py + ph * (0.28 + r * 0.22)),
                    (px + pw * 0.88, py + ph * (0.28 + r * 0.22))],
                   fill=(180, 180, 180), width=1)
        if i == 0:
            d.line([(px + pw * 0.14, py + ph * 0.50), (px + pw * 0.34, py + ph * 0.72),
                    (px + pw * 0.82, py + ph * 0.30)], fill=(27, 94, 32), width=3)
        elif i == 1:
            d.line([(px + pw * 0.20, py + ph * 0.32), (px + pw * 0.78, py + ph * 0.68)],
                   fill=(179, 32, 44), width=2)
            d.line([(px + pw * 0.78, py + ph * 0.32), (px + pw * 0.20, py + ph * 0.68)],
                   fill=(179, 32, 44), width=2)
    # big green tick
    d.line([(x + w * 0.30, y + h * 0.62), (x + w * 0.42, y + h * 0.80),
            (x + w * 0.68, y + h * 0.42)], fill=(27, 94, 32), width=4)
    # pencil
    d.polygon([(x + w * 0.78, y + h * 0.80), (x + w * 0.94, y + h * 0.62),
               (x + w * 0.96, y + h * 0.66), (x + w * 0.80, y + h * 0.84)],
              fill=(179, 32, 44))


SCENES = {"ukraine": scene_ukraine, "forthood": scene_forthood,
          "rekodiq": scene_rekodiq, "gambia": scene_gambia,
          "gaza": scene_gaza, "riyadh": scene_riyadh,
          "tankers": scene_tankers, "doha": scene_doha,
          "machado": scene_machado, "hadjar": scene_hadjar,
          "chelsea": scene_chelsea, "spicejet": scene_spicejet,
          "nz": scene_nz}

# ------------------------------------------------------------------ stories
# heroes: (num, group, tag, headline, body, why, source, scene)
# why is "" except on the three big heroes.
HEROES = [
    (1, "EUROPE", "CONFIRMED",
     "RUSSIAN STRIKES KILL 12 ACROSS UKRAINE",
     "25 cruise missiles and 123 drones hit cities and the Kaniv dam; 4 killed in Zaporizhzhia.",
     "WHY IT MATTERS: Moscow's biggest assault yet.",
     "Reuters", "ukraine"),
    (2, "N. AMERICA", "CONFIRMED",
     "FORT HOOD GUNMAN EXECUTED",
     "Nidal Hasan shot by firing squad at 1:17 p.m. CST - the first US military execution since 1961.",
     "WHY IT MATTERS: Ends a 17-year case.",
     "AP", "forthood"),
    (3, "ASIA", "CONFIRMED",
     "REKO DIQ SIEGE ENDS: 8 HOSTAGES DEAD",
     "1 Australian, 2 South Africans, 5 Pakistanis killed; 7 attackers and 1 soldier dead.",
     "WHY IT MATTERS: A blow to Pakistan's mine.",
     "AP", "rekodiq"),
    (4, "AFRICA", "CONFIRMED", "GAMBIA VOTES FOR PRESIDENT",
     "Barrow seeks a third term; 1.15m voters, 7 candidates.",
     "", "Reuters", "gambia"),
    (5, "MIDDLE EAST", "CONFIRMED", "STORMS FLOOD 12 GAZA CAMPS",
     "Third winter wave floods 11,130 tents; 220,000 people affected.",
     "", "Gaza officials", "gaza"),
    (6, "MIDDLE EAST", "CONFIRMED", "HOUTHI MISSILE DOWNED OVER RIYADH",
     "Saudi defences destroy a missile; a second hits Farasan pier.",
     "", "Reuters", "riyadh"),
    (7, "MIDDLE EAST", "CLAIM", "IRAN SAYS 5 TANKERS EXPLODED",
     "IRGC claims five tankers caught fire east of Hormuz; unconfirmed.",
     "", "IRNA", "tankers"),
    (8, "MIDDLE EAST", "CONFIRMED", "DOHA FORUM OPENS, GUTERRES HONOURED",
     "24th forum opens; 6,750 people from 126 countries attend.",
     "", "QNA", "doha"),
    (9, "S. AMERICA", "CONFIRMED", "STONES THROWN AT MACHADO CONVOY",
     "Attackers hurl stones and bottles at the convoy; no one is hurt.",
     "", "Reuters", "machado"),
    (10, "SPORT", "CONFIRMED", "HADJAR TAKES FIRST F1 POLE",
     "Rookie stuns Abu Dhabi, 1:23.956, ahead of Antonelli.",
     "", "F1", "hadjar"),
    (11, "SPORT", "CONFIRMED", "CHELSEA ROUT LIVERPOOL 3-0",
     "Caicedo, Emegha and Estevao score; Barcola sent off.",
     "", "Reuters", "chelsea"),
    (12, "ASIA", "CONFIRMED", "SPICEJET GROUNDS ALL FLIGHTS",
     "Scheduled flights halt Dec 5-10; charters fly on.",
     "", "Airline", "spicejet"),
    (13, "OCEANIA", "CONFIRMED", "NZ RECOUNT KEEPS LABOUR SEAT",
     "McAnulty holds Wairarapa by 175 votes, 19,863 to 19,688.",
     "", "Reuters", "nz"),
]

# also: (num, text, source)
ALSO = [
    (14, "Tanker hit off Fujairah; 3 crew in hospital", "UKMTO"),
    (15, "Vought: $1.5tn defence split in two", "Aviation Week"),
    (16, "Narang elected Indian Olympic chief", "Reuters"),
    (17, "Orsay turns 40 with free weekend", "Musee d'Orsay"),
    (18, "FBI warns on AI hacking tool Artex", "FBI"),
    (19, "India-Bangladesh boundary talks close", "ANI"),
    (20, "SpaceX launches NROL-132 satellites", "Spaceflight Now"),
    (21, "Man Utd-Coventry kickoff delayed by fan protest", "AP"),
    (22, "Dachshund Christmas parade fills Zagreb", "AP"),
    (23, "China fires water cannon at Philippine ship", "PCG"),
    (24, "France to halve Russian tourist visas by 2027", "Reuters"),
    (25, "MI6 chief warns of AI's 'catastrophic risks'", "AP"),
    (26, "Syria navy chief among 4 killed in Saudi exercise", "AP"),
    (27, "Nobel Peace Prize chief denied second term", "AP"),
    (28, "Stocks slide: S&P -1.5%, Nikkei -2.7%", "Markets"),
    (29, "Belgium PM calls new coalition talks", "Reuters"),
    (30, "AfD seeks first state premier", "Reuters"),
]

NUMBERS = [
    ("12", "killed in Russian strikes"),
    ("8", "hostages dead at Reko Diq"),
    ("1961", "last US military execution"),
    ("5", "tankers Iran says exploded"),
    ("123", "Russian drones launched"),
    ("7", "candidates in Gambia's vote"),
]

TIMELINE = [
    ("04:37", "NZ recount confirms Labour"),
    ("04:56", "Tanker hit off Fujairah"),
    ("08:00", "Gambia polls open"),
    ("09:59", "Reuters: 12 killed in Ukraine"),
    ("15:27", "Hadjar takes pole"),
    ("19:17", "Hasan pronounced dead"),
]

# hero pin locations (lon, lat) on the world map; offsets shift the number
# badge away from the true spot, joined by a leader line.
PINS = {
    1: (30.5, 50.4), 2: (-97.8, 31.1), 3: (62.0, 29.0), 4: (-16.6, 13.5),
    5: (34.5, 31.5), 6: (46.7, 24.7), 7: (56.5, 26.5), 8: (51.5, 25.3),
    9: (-69.7, 9.0), 10: (54.4, 24.5), 11: (-0.1, 51.5), 12: (77.2, 28.6),
    13: (175.6, -41.2),
}
PIN_DX = {1: (-44, -22), 3: (-10, -30), 5: (-44, -20), 6: (-44, 16),
          7: (40, -26), 8: (44, 20), 10: (48, -6), 12: (24, 14),
          13: (-18, -8)}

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


# ------------------------------------------------------------------ layout
def hero_badge(d, x, y, n):
    d.ellipse([x, y, x + 22, y + 22], fill=CRIMSON, outline=WHITE, width=2)
    t = str(n)
    f = font(F_SANS_B, 12)
    d.text((x + 11 - d.textlength(t, font=f) / 2, y + 4), t, font=f, fill=WHITE)


def draw_masthead(d):
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.text((16, 10), "THE WORLD IN ONE DAY", font=font(F_SERIF_B, 30), fill=WHITE)
    date = "SATURDAY 5 DECEMBER 2026"
    df = font(F_SANS_B, 19)
    d.text((W - 16 - d.textlength(date, font=df), 14), date, font=df,
           fill=(240, 200, 90))
    sub = ("30 STORIES  ·  6 CONTINENTS  ·  EVERY STORY HAPPENED OR WAS "
           "FIRST REPORTED ON SAT 5 DEC 2026")
    d.text((16, 54), sub, font=font(F_SANS_B, 11), fill=(190, 196, 205))
    d.rectangle([0, 80, W, 83], fill=CRIMSON)
    # headline teaser ticker
    tick = ("RUSSIA STRIKES KILL 12  —  FORT HOOD GUNMAN EXECUTED  —  "
            "REKO DIQ SIEGE ENDS, 8 HOSTAGES DEAD  —  GAMBIA VOTES")
    tf = font(F_SANS_B, 11)
    d.text(((W - d.textlength(tick, font=tf)) / 2, 87), tick, font=tf, fill=NAVY)
    d.line([(16, 103), (W - 16, 103)], fill=LINE, width=1)


def draw_big_hero(d, h, x, y, w, hh):
    n, group, tag, headline, body, why, source, scene = h
    d.rounded_rectangle([x, y, x + w, y + 92], radius=6, fill=(220, 220, 220))
    SCENES[scene](d, x, y, w, 92)
    hero_badge(d, x + 6, y + 6, n)
    d.text((x + 2, y + 97), group, font=font(F_SANS_B, 9), fill=MUTED)
    _, by = text_block(d, x, y + 110, headline, font(F_SANS_B, 15), INK, w,
                       leading=18, max_lines=2)
    _, by2 = text_block(d, x, by + 2, body, font(F_SANS, 11), (50, 50, 50), w,
                        leading=13, max_lines=2)
    _, by3 = text_block(d, x, by2 + 2, why, font(F_SANS_B, 10), TEAL, w,
                        leading=12, max_lines=1)
    cw = tag_chip(d, x, y + hh - 15, tag, TAG_FILL[tag])
    sf = font(F_SANS, 10)
    d.text((x + cw + 6, y + hh - 13), source, font=sf, fill=MUTED)


def draw_medium_hero(d, h, x, y, w, hh):
    n, group, tag, headline, body, why, source, scene = h
    d.rounded_rectangle([x, y, x + w, y + 48], radius=5, fill=(220, 220, 220))
    SCENES[scene](d, x, y, w, 48)
    hero_badge(d, x + 4, y + 4, n)
    _, by = text_block(d, x, y + 53, headline, font(F_SANS_B, 11), INK, w,
                       leading=13, max_lines=2)
    _, by2 = text_block(d, x, by + 2, body, font(F_SANS, 10), (50, 50, 50), w,
                        leading=12, max_lines=2)
    cw = tag_chip(d, x, y + hh - 14, tag, TAG_FILL[tag])
    sf = font(F_SANS, 9)
    d.text((x + cw + 5, y + hh - 12), source, font=sf, fill=MUTED)


def draw_numbers(d):
    y0, y1 = 572, 618
    d.rectangle([0, y0, W, y1], fill=(238, 232, 214))
    d.line([(0, y0), (W, y0)], fill=LINE, width=1)
    d.line([(0, y1), (W, y1)], fill=LINE, width=1)
    cw = W / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        cx = cw * i + cw / 2
        nf = font(F_SANS_B, 22)
        d.text((cx - d.textlength(num, font=nf) / 2, y0 + 4), num, font=nf,
               fill=NAVY)
        cf = font(F_SANS, 10)
        d.text((cx - d.textlength(cap, font=cf) / 2, y0 + 30), cap, font=cf,
               fill=MUTED)
        if i:
            d.line([(cw * i, y0 + 7), (cw * i, y1 - 7)], fill=LINE, width=1)


def draw_timeline(d):
    y0 = 622
    d.text((16, y0 + 13), "THE DAY IN UTC", font=font(F_SANS_B, 11), fill=NAVY)
    line_y = y0 + 26
    x0 = 150
    d.line([(x0, line_y), (W - 16, line_y)], fill=(150, 144, 132), width=2)
    seg = (W - 16 - x0) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = x0 + seg * i + seg / 2
        d.ellipse([cx - 5, line_y - 5, cx + 5, line_y + 5], fill=CRIMSON,
                  outline=WHITE, width=1)
        tf = font(F_SANS_B, 11)
        d.text((cx - d.textlength(t, font=tf) / 2, y0 + 2), t, font=tf,
               fill=CRIMSON)
        lf = font(F_SANS, 9)
        d.text((cx - d.textlength(label, font=lf) / 2, line_y + 8), label,
               font=lf, fill=(50, 50, 50))


def draw_map(d):
    y0 = 672
    d.text((16, y0), "WHERE IT HAPPENED  ·  PINS 1-13  ·  6 CONTINENTS",
           font=font(F_SANS_B, 11), fill=NAVY)
    mx0, my0, mx1, my1 = 16, y0 + 16, W - 16, 800
    mw, mh = mx1 - mx0, my1 - my0
    d.rectangle([mx0, my0, mx1, my1], fill=(226, 234, 238), outline=LINE, width=1)

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (75 - lat) / 135 * mh)

    for pts in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=(150, 170, 158))
    pf = font(F_SANS_B, 8)
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        dx, dy = PIN_DX.get(n, (0, 0))
        bx, by = px + dx, py + dy
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=CRIMSON)
        if (dx, dy) != (0, 0):
            d.line([(px, py), (bx, by)], fill=CRIMSON, width=1)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=CRIMSON, outline=WHITE,
                  width=1)
        t = str(n)
        d.text((bx - d.textlength(t, font=pf) / 2, by - 5), t, font=pf,
               fill=WHITE)


def draw_also(d):
    y0 = 806
    d.text((16, y0), "ALSO ON SATURDAY 5 DECEMBER  —  17 MORE",
           font=font(F_SANS_B, 13), fill=NAVY)
    d.line([(16, y0 + 18), (W - 16, y0 + 18)], fill=LINE, width=1)
    col_w = 322
    f = font(F_SANS, 10)
    bf = font(F_SANS_B, 10)
    for i, (n, text, source) in enumerate(ALSO):
        col = i // 6
        row = i % 6
        x = 16 + col * 336
        y = y0 + 24 + row * 18
        d.text((x, y), f"{n}.", font=bf, fill=CRIMSON)
        tx = x + 24
        full = f"{text} - {source}"
        while d.textlength(full, font=f) > col_w - 24 and len(full) > 10:
            full = full[:-5].rstrip() + "..."
        d.text((tx, y), full, font=f, fill=INK)


def draw_footer(d):
    y = 938
    d.line([(16, y), (W - 16, y)], fill=LINE, width=1)
    f = font(F_SANS, 10)
    dc = ("DATE CHECK - every story above happened or was first reported on "
          "Sat 5 Dec 2026. LEFT OUT, NOT 5 DEC: F-16 down near Hormuz (Fri 4 Dec) - "
          "US jobs -6,000 (Fri 4 Dec) - Bolton jailed 6 months (Fri 4 Dec) - "
          "Papua toll 64 (Fri 4 Dec) - Cuba leaflet flight (Fri 4 Dec) - "
          "Israel kills six in S. Syria (Fri 4 Dec) - Tunisia boat, 23 drown "
          "(Fri 4 Dec) - Sydney 40C heat (Fri 4 Dec) - Gukesh-Sindarov draw "
          "(Fri 4 Dec) - RBI repo hike to 6.00% (Fri 4 Dec).")
    _, y2 = text_block(d, 16, y + 5, dc, f, (60, 58, 52), W - 32, leading=12,
                       max_lines=3)
    sf = font(F_SANS, 9)
    src = ("SOURCES: Reuters - AP - F1 - QNA - IRNA - UKMTO - Aviation Week - "
           "Spaceflight Now - ANI - FBI - Musee d'Orsay - PCG")
    d.text((16, y2 + 3), src, font=sf, fill=MUTED)
    leg = ("CONFIRMED - verified by wire reporting  -  OFFICIAL - government "
           "or official source  -  REPORTED - reported, not fully confirmed  -  "
           "CLAIM - one party's claim, unverified")
    d.text((16, y2 + 16), leg, font=sf, fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    # big heroes: 3 across
    for i, h in enumerate(HEROES[:3]):
        draw_big_hero(d, h, 16 + i * 336, 106, 322, 206)
    # medium heroes: 5 cols x 2 rows
    for i, h in enumerate(HEROES[3:]):
        col, row = i % 5, i // 5
        draw_medium_hero(d, h, 16 + col * 200, 318 + row * 124, 190, 122)
    draw_numbers(d)
    draw_timeline(d)
    draw_map(d)
    draw_also(d)
    draw_footer(d)
    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print(f"{OUT}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    assert len(data) <= 1048576, "over 1 MiB"
    print("OK: 30 stories, 13 scenes, 6 numbers, 6 timeline points, 13 pins")


if __name__ == "__main__":
    main()
