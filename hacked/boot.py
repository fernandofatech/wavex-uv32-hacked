#!/usr/bin/env python3
"""Start-up picture of the Hacked Edition: 240 x 320, clean.
Dark slate, the name, a calm spectrum line and the bands the radio may use.
The bottom 42 dots stay plain: the radio writes the call sign and Studio's second line there.
python3 hacked/boot.py → hacked/boot.png (and boot-preview.png, 3x)."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 240, 320
AQUI = Path(__file__).resolve().parent
SUP = '/System/Library/Fonts/Supplemental/'
BG = (11, 14, 19)
CARD = (22, 28, 36)
TEXT = (241, 244, 248)
DIM = (138, 148, 163)
ACCENT = (77, 163, 255)
GREEN = (52, 211, 153)


def font(name, size):
    return ImageFont.truetype(SUP + name, size)


def main():
    S = 3
    w, h = W * S, H * S
    img = Image.new('RGBA', (w, h), BG + (255,))

    # a soft glow behind the title
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-40 * S, -60 * S, 200 * S, 120 * S], fill=ACCENT + (40,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40 * S)))
    d = ImageDraw.Draw(img)

    d.text((16 * S, 22 * S), 'UV-32', font=font('Arial Bold.ttf', 50 * S), fill=TEXT)
    px, py = 18 * S, 86 * S                    # the edition, in a pill
    d.rounded_rectangle([px, py, px + 58 * S, py + 20 * S], radius=10 * S, fill=ACCENT)
    d.text((px + 29 * S, py + 10 * S), 'HX', font=font('DIN Alternate Bold.ttf', 14 * S), fill=BG, anchor='mm')
    d.text((px + 68 * S, py + 10 * S), 'Hacked Edition', font=font('DIN Alternate Bold.ttf', 14 * S), fill=DIM, anchor='lm')

    # spectrum card: a calm noise floor with a few stations
    cx0, cy0, cx1, cy1 = 14 * S, 128 * S, 226 * S, 218 * S
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=12 * S, fill=CARD)
    base = cy1 - 14 * S
    for gx in range(cx0 + 20 * S, cx1, 32 * S):
        d.line([(gx, cy0 + 10 * S), (gx, base)], fill=(32, 40, 51), width=S)
    pts = []
    for i in range(201):
        t = i / 200
        y = 6 + 3 * math.sin(t * 61) + 2 * math.sin(t * 137)
        for c, hgt, wid in ((0.22, 46, 5), (0.47, 62, 4), (0.74, 34, 6)):
            y += hgt * math.exp(-((t - c) * 100 / wid) ** 2)
        pts.append((cx0 + 10 * S + t * (cx1 - cx0 - 20 * S), base - y * S))
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts + [(pts[-1][0], base), (pts[0][0], base)], fill=ACCENT + (60,))
    img = Image.alpha_composite(img, layer)
    d = ImageDraw.Draw(img)
    d.line(pts, fill=ACCENT, width=2 * S, joint='curve')
    d.line([(cx0 + 10 * S, base), (cx1 - 10 * S, base)], fill=(48, 58, 72), width=S)

    f = font('DIN Alternate Bold.ttf', 12 * S)   # the bands, as two rows
    d.ellipse([16 * S, 236 * S, 24 * S, 244 * S], fill=GREEN)
    d.text((30 * S, 240 * S), 'TX  144-148 / 430-440 MHz', font=f, fill=TEXT, anchor='lm')
    d.ellipse([16 * S, 256 * S, 24 * S, 264 * S], fill=ACCENT)
    d.text((30 * S, 260 * S), 'RX  VHF / UHF / FM / AM', font=f, fill=DIM, anchor='lm')

    img = img.convert('RGB')
    ImageDraw.Draw(img).rectangle([0, 278 * S, w, h], fill=BG)   # the bottom band is the radio's
    small_img = img.resize((W, H), Image.LANCZOS)
    small_img.save(AQUI / 'boot.png')
    small_img.resize((W * 3, H * 3), Image.NEAREST).save(AQUI / 'boot-preview.png')
    print('boot.png', small_img.size)


if __name__ == '__main__':
    main()
