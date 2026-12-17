#!/usr/bin/env python3
"""36x36 one-bit icons of the Hacked Edition apps (BAND, CW), printed as C rows for src/icons36.h."""
from PIL import Image, ImageDraw, ImageFont


def icon(draw_fn):
    im = Image.new('1', (36, 36), 0)
    draw_fn(ImageDraw.Draw(im))
    rows = []
    for y in range(36):
        bits = [im.getpixel((x, y)) for x in range(36)] + [0] * 4
        rows += [sum((1 if bits[b * 8 + i] else 0) << (7 - i) for i in range(8)) for b in range(5)]
    return rows


def band(d):                       # a spectrum of bars under a bracket: "pick a band"
    hs = [8, 14, 22, 30, 22, 12, 18, 26, 16, 9]
    for i, h in enumerate(hs):
        x = 2 + i * 3 + (i // 5) * 2
        d.rectangle([x, 33 - h, x + 1, 33], fill=1)
    d.line([(1, 34), (34, 34)], fill=1, width=1)
    d.polygon([(17, 0), (13, 5), (21, 5)], fill=1)


def cw(d):                         # C W in Morse: -.-. .--
    f = ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', 20)
    d.text((7, 0), 'CW', font=f, fill=1)
    x = 1
    for el in '-.-.':
        w = 7 if el == '-' else 3
        d.rectangle([x, 24, x + w - 1, 27], fill=1)
        x += w + 2
    x = 4
    for el in '.--':
        w = 7 if el == '-' else 3
        d.rectangle([x + 6, 31, x + 5 + w, 34], fill=1)
        x += w + 2


for name, fn in (('BAND', band), ('CW', cw)):
    print('  {' + ','.join(map(str, icon(fn))) + '},  /* ' + name + ' (Hacked Edition) */')


def sos(d):                        # warning triangle with an exclamation mark
    d.polygon([(18, 1), (35, 33), (1, 33)], fill=1)
    d.polygon([(18, 8), (29, 29), (7, 29)], fill=0)
    d.rectangle([16, 13, 19, 22], fill=1)
    d.rectangle([16, 25, 19, 27], fill=1)

print('  {' + ','.join(map(str, icon(sos))) + '},  /* SOS (Hacked Edition) */')
