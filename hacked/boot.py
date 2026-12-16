#!/usr/bin/env python3
"""Start-up picture of the Hacked Edition: 240 x 320, cyberpunk, PU2TQF.
python3 hacked/boot.py → hacked/boot.png (and boot-preview.png, 3x)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 240, 320
AQUI = Path(__file__).resolve().parent
SUP = '/System/Library/Fonts/Supplemental/'
BG = (6, 4, 14)
CYAN = (0, 240, 255)
MAG = (255, 30, 200)
YEL = (255, 230, 0)
PUR = (140, 60, 255)


def font(name, size):
    return ImageFont.truetype(name, size)


def glow(base, layer, radius, times=2):
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    for _ in range(times):
        base = Image.alpha_composite(base, g)
    return Image.alpha_composite(base, layer)


def main():
    random.seed(73)
    S = 3                                    # draw at 3x and shrink: smooth lines on the small screen
    w, h = W * S, H * S
    img = Image.new('RGBA', (w, h), BG + (255,))
    d = ImageDraw.Draw(img)

    # sky: vertical gradient purple → black
    for y in range(h // 2):
        t = y / (h / 2)
        c = tuple(int(BG[i] * t + (40, 6, 60)[i] * (1 - t)) for i in range(3))
        d.line([(0, y), (w, y)], fill=c + (255,))

    # neon sun with bands
    sun = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun)
    cx, cy, r = w // 2, int(h * 0.555), 52 * S
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(YEL[i] * (1 - t) + MAG[i] * t) for i in range(3))
        half = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
        band = (y - (cy - r)) // (5 * S)
        if y > cy - r * 0.45 and band % 2 and (cy - y) < r * 0.6:
            continue
        sd.line([(cx - half, y), (cx + half, y)], fill=col + (255,))
    img = glow(img, sun, 14 * S, 1)

    # city skyline in front of the sun
    d = ImageDraw.Draw(img)
    x = 0
    horizon = int(h * 0.60)
    while x < w:
        bw = random.randint(10, 26) * S
        bh = random.randint(10, 46) * S
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=(10, 6, 24, 255))
        for wy in range(horizon - bh + 4 * S, horizon - 3 * S, 6 * S):
            for wx in range(x + 3 * S, x + bw - 3 * S, 5 * S):
                if random.random() < 0.22:
                    d.rectangle([wx, wy, wx + S, wy + S], fill=random.choice([CYAN, MAG, YEL]) + (255,))
        x += bw + random.randint(0, 3) * S
    # antenna mast with waves on the tallest building
    ax = int(w * 0.72)
    d.rectangle([ax - 9 * S, horizon - 70 * S, ax + 9 * S, horizon], fill=(10, 6, 24, 255), outline=PUR + (255,), width=S)
    d.ellipse([ax - 2 * S, horizon - 102 * S, ax + 2 * S, horizon - 98 * S], fill=MAG + (255,))
    d.line([(ax, horizon - 70 * S), (ax, horizon - 100 * S)], fill=CYAN + (255,), width=S)
    waves = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(waves)
    for k in range(1, 4):
        rr = k * 9 * S
        box = [ax - rr, horizon - 100 * S - rr, ax + rr, horizon - 100 * S + rr]
        wd.arc(box, 200, 340, fill=CYAN + (255,), width=S)
    img = glow(img, waves, 4 * S, 1)

    # perspective grid floor
    grid = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for i in range(-14, 15):
        gd.line([(cx + i * 9 * S, horizon), (cx + i * 90 * S, h)], fill=MAG + (255,), width=S)
    y, step = horizon, 3 * S
    while y < h:
        gd.line([(0, y), (w, y)], fill=MAG + (255,), width=S)
        step = int(step * 1.32) + S
        y += step
    img = glow(img, grid, 3 * S, 1)

    # title block
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    f_big = font(SUP + 'Impact.ttf', 50 * S)
    f_mono = font(SUP + 'Andale Mono.ttf', 11 * S)
    f_tag = font(SUP + 'DIN Condensed Bold.ttf', 22 * S)
    t = 'UV-32'
    tw = ld.textlength(t, font=f_big)
    ty = 14 * S
    ld.text(((w - tw) / 2 - 3 * S, ty), t, font=f_big, fill=MAG + (255,))       # chromatic split
    ld.text(((w - tw) / 2 + 3 * S, ty), t, font=f_big, fill=CYAN + (255,))
    ld.text(((w - tw) / 2, ty), t, font=f_big, fill=(245, 245, 255, 255))
    tag = 'HACKED EDITION'
    tw = ld.textlength(tag, font=f_tag)
    ld.rectangle([(w - tw) / 2 - 6 * S, 70 * S, (w + tw) / 2 + 6 * S, 94 * S], fill=YEL + (255,))
    ld.text(((w - tw) / 2, 71 * S), tag, font=f_tag, fill=BG + (255,))
    img = glow(img, layer, 6 * S, 1)

    # glitch slices
    for _ in range(7):
        y0 = random.randint(16, 60) * S
        hh = random.randint(1, 2) * S
        dx = random.choice([-1, 1]) * random.randint(2, 5) * S
        strip = img.crop((0, y0, w, y0 + hh))
        img.paste(strip, (dx, y0))

    # terminal lines over the floor
    d = ImageDraw.Draw(img)
    lines = ['> rx 14-660 / 894-1850 MHz', '> tx 144-148 / 430-440 (BR ham)', '> band scan cw sat aprs pager', '> PU2TQF // root access granted']
    yy = int(h * 0.68)
    d.rectangle([6 * S, yy - 5 * S, w - 6 * S, yy + 4 * 15 * S + 2 * S], fill=(4, 2, 10, 255), outline=CYAN + (255,), width=S)
    for ln in lines:
        d.text((12 * S, yy), ln, font=f_mono, fill=(CYAN if ln[2:4] != 'PU' else YEL) + (255,))
        yy += 15 * S

    # scanlines and vignette
    sl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sld = ImageDraw.Draw(sl)
    for y in range(0, h, 3 * S):
        sld.line([(0, y), (w, y)], fill=(0, 0, 0, 70), width=S)
    img = Image.alpha_composite(img, sl)

    small = img.convert('RGB').resize((W, H), Image.LANCZOS)
    small.save(AQUI / 'boot.png')
    small.resize((W * 3, H * 3), Image.NEAREST).save(AQUI / 'boot-preview.png')
    print('ok', AQUI / 'boot.png')


if __name__ == '__main__':
    main()
