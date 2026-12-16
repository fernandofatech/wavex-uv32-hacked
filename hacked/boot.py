#!/usr/bin/env python3
"""Start-up picture of the Hacked Edition: 240 x 320, military, with a tribute to Ukraine.
The bottom 42 dots stay plain: the radio writes the call sign and Studio's second line there.
python3 hacked/boot.py → hacked/boot.png (and boot-preview.png, 3x)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 240, 320
AQUI = Path(__file__).resolve().parent
SUP = '/System/Library/Fonts/Supplemental/'
BG = (10, 15, 7)
OLIVE = (36, 48, 24)
KHAKI = (201, 185, 138)
AMBER = (224, 176, 64)
PHOS = (124, 255, 79)
UA_B = (0, 87, 183)
UA_Y = (255, 215, 0)


def font(name, size):
    return ImageFont.truetype(SUP + name, size)


def main():
    random.seed(1991)                          # the year of Ukraine's independence
    S = 3
    w, h = W * S, H * S
    img = Image.new('RGBA', (w, h), BG + (255,))
    d = ImageDraw.Draw(img)

    # topographic contours, faint, like a field map
    for k in range(9):
        cx, cy = random.uniform(0, w), random.uniform(0, h * 0.8)
        for ring in range(1, 9):
            r = ring * random.uniform(22, 30) * S / 3 * 3
            pts = []
            for i in range(73):
                a = i / 72 * 2 * math.pi
                rr = r * (1 + 0.18 * math.sin(3 * a + k) + 0.08 * math.sin(7 * a + ring))
                pts.append((cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)))
            d.line(pts, fill=(22, 31, 15), width=S)
    # grid squares with map numbers
    for x in range(0, w, 60 * S):
        d.line([(x, 0), (x, h)], fill=(26, 36, 18), width=1)
    for y in range(0, h, 60 * S):
        d.line([(0, y), (w, y)], fill=(26, 36, 18), width=1)

    # title
    d.text((10 * S, 4 * S), 'UV-32', font=font('Impact.ttf', 40 * S), fill=KHAKI)
    d.text((10 * S, 45 * S), 'TACTICAL // HACKED EDITION', font=font('DIN Condensed Bold.ttf', 12 * S), fill=AMBER)
    # small flag, top right
    fx, fy = 182 * S, 12 * S
    d.rectangle([fx, fy, fx + 46 * S, fy + 15 * S], fill=UA_B)
    d.rectangle([fx, fy + 15 * S, fx + 46 * S, fy + 30 * S], fill=UA_Y)
    d.rectangle([fx, fy, fx + 46 * S, fy + 30 * S], outline=KHAKI, width=S)

    # radar scope
    cx, cy, R = 120 * S, 140 * S, 62 * S
    scope = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scope)
    for k in range(60):                        # the sweep, fading behind
        a0 = math.radians(-50 - k * 1.2)
        a1 = math.radians(-50 - (k + 1) * 1.2)
        alpha = int(170 * (1 - k / 60) ** 2)
        sd.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                    (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=PHOS + (alpha,))
    img = Image.alpha_composite(img, scope.filter(ImageFilter.GaussianBlur(S)))
    d = ImageDraw.Draw(img)
    for r in (R, R * 2 // 3, R // 3):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 140, 40), width=S)
    d.line([(cx - R, cy), (cx + R, cy)], fill=(60, 140, 40), width=S)
    d.line([(cx, cy - R), (cx, cy + R)], fill=(60, 140, 40), width=S)
    for deg in range(0, 360, 10):
        a = math.radians(deg)
        r0 = R + (2 if deg % 30 else 5) * S
        d.line([(cx + R * math.cos(a), cy + R * math.sin(a)), (cx + r0 * math.cos(a), cy + r0 * math.sin(a))],
               fill=(90, 170, 60), width=S)
    a = math.radians(-50)
    d.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=PHOS, width=2 * S)
    glowl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glowl)
    for bx, by, br in ((0.34, -0.42, 4), (-0.5, 0.2, 3), (0.12, 0.55, 3), (0.62, 0.18, 2)):
        x, y = cx + bx * R, cy + by * R
        gd.ellipse([x - br * S, y - br * S, x + br * S, y + br * S], fill=UA_Y + (255,))
    img = Image.alpha_composite(img, glowl.filter(ImageFilter.GaussianBlur(2 * S)))
    img = Image.alpha_composite(img, glowl)
    d = ImageDraw.Draw(img)
    small = font('DIN Condensed Bold.ttf', 10 * S)
    for txt, ang in (('N', -90), ('E', 0), ('S', 90), ('W', 180)):
        a = math.radians(ang)
        tx, ty = cx + (R + 11 * S) * math.cos(a), cy + (R + 11 * S) * math.sin(a)
        d.text((tx, ty), txt, font=small, fill=KHAKI, anchor='mm')

    # HUD brackets around the scope
    L = 14 * S
    for (x, y, sx, sy) in ((40, 58, 1, 1), (200, 58, -1, 1), (40, 214, 1, -1), (200, 214, -1, -1)):
        x, y = x * S, y * S
        d.line([(x, y), (x + sx * L, y)], fill=AMBER, width=2 * S)
        d.line([(x, y), (x, y + sy * L)], fill=AMBER, width=2 * S)

    # Ukraine: the flag across, the salute and its answer
    y0 = 218 * S
    d.rectangle([0, y0, w, y0 + 24 * S], fill=UA_B)
    d.rectangle([0, y0 + 24 * S, w, y0 + 48 * S], fill=UA_Y)
    uni = font('Arial Unicode.ttf', 15 * S)
    d.text((w / 2, y0 + 12 * S), 'СЛАВА УКРАЇНІ', font=uni, fill=UA_Y, anchor='mm', stroke_width=S // 2, stroke_fill=UA_Y)
    d.text((w / 2, y0 + 36 * S), 'ГЕРОЯМ СЛАВА', font=uni, fill=UA_B, anchor='mm', stroke_width=S // 2, stroke_fill=UA_B)

    # terminal lines
    mono = font('DIN Condensed Bold.ttf', 11 * S)
    d.text((8 * S, 268 * S), '> TX 144-148 / 430-440   RX 14-1850 MHz', font=mono, fill=AMBER)

    img = img.convert('RGB')
    # the bottom band is the radio's
    ImageDraw.Draw(img).rectangle([0, 278 * S, w, h], fill=BG)
    # scanlines, very light
    sl = ImageDraw.Draw(img)
    for y in [v for v in range(0, 278 * S, 3 * S) if not 218 * S <= v <= 266 * S]:
        sl.line([(0, y), (w, y)], fill=(0, 0, 0), width=1)
    small_img = img.resize((W, H), Image.LANCZOS)
    small_img.save(AQUI / 'boot.png')
    small_img.resize((W * 3, H * 3), Image.NEAREST).save(AQUI / 'boot-preview.png')
    print('boot.png', small_img.size)


if __name__ == '__main__':
    main()
