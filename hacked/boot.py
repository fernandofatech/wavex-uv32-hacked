#!/usr/bin/env python3
"""Start-up picture of the Hacked Edition: 240 x 320, clean.
Dark slate, the name, the start tune as Morse (V, Beethoven 5), what the radio does and its bands.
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

    # the start tune is Beethoven's Fifth, which is also V in Morse: dit dit dit dah
    cx0, cy0, cx1, cy1 = 14 * S, 120 * S, 226 * S, 178 * S
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=12 * S, fill=CARD)
    x, y = 28 * S, 140 * S
    for k in range(3):
        d.ellipse([x, y, x + 12 * S, y + 12 * S], fill=ACCENT)
        x += 20 * S
    d.rounded_rectangle([x, y, x + 40 * S, y + 12 * S], radius=6 * S, fill=ACCENT)
    d.text((158 * S, 146 * S), 'V', font=font('Arial Bold.ttf', 34 * S), fill=TEXT, anchor='mm')
    d.text((198 * S, 147 * S), 'Morse', font=font('DIN Alternate Bold.ttf', 11 * S), fill=DIM, anchor='mm')
    d.text((28 * S, 166 * S), "Beethoven's 5th: the start tune", font=font('DIN Alternate Bold.ttf', 10 * S), fill=DIM, anchor='lm')

    # what the radio does, as chips
    f = font('DIN Alternate Bold.ttf', 11 * S)
    for i, (name, col) in enumerate((('SCOPE', ACCENT), ('SAT', (251, 146, 60)), ('GPS', ACCENT),
                                     ('APRS', GREEN), ('CW', (251, 191, 36)), ('FM', (56, 189, 248)))):
        r, c = divmod(i, 3)
        x0, y0 = 14 * S + c * 72 * S, 188 * S + r * 24 * S
        d.rounded_rectangle([x0, y0, x0 + 66 * S, y0 + 19 * S], radius=9 * S, fill=CARD)
        d.ellipse([x0 + 8 * S, y0 + 7 * S, x0 + 13 * S, y0 + 12 * S], fill=col)
        d.text((x0 + 38 * S, y0 + 10 * S), name, font=f, fill=TEXT, anchor='mm')

    f = font('DIN Alternate Bold.ttf', 12 * S)   # the bands, as two rows
    d.ellipse([16 * S, 242 * S, 24 * S, 250 * S], fill=GREEN)
    d.text((30 * S, 246 * S), 'TX  144-148 / 430-440 MHz', font=f, fill=TEXT, anchor='lm')
    d.ellipse([16 * S, 260 * S, 24 * S, 268 * S], fill=ACCENT)
    d.text((30 * S, 264 * S), 'RX  VHF / UHF / AIR / FM', font=f, fill=DIM, anchor='lm')

    img = img.convert('RGB')
    ImageDraw.Draw(img).rectangle([0, 278 * S, w, h], fill=BG)   # the bottom band is the radio's
    small_img = img.resize((W, H), Image.LANCZOS)
    small_img.save(AQUI / 'boot.png')
    small_img.resize((W * 3, H * 3), Image.NEAREST).save(AQUI / 'boot-preview.png')
    print('boot.png', small_img.size)


if __name__ == '__main__':
    main()
