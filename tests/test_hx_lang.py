#!/usr/bin/env python3
"""Hacked Edition hx2 host checks (no radio, no serial port):

1. hacked/idiomas.tsv passes tools/hxlang.py check: no translation longer than its English text, only the
   characters the screen fonts have, no two texts of the program with the same key, the pack fits its room.
2. The pack is looked up here exactly as tr() in src/main.c does it (binary search over the FNV-1a keys,
   the text cut at the first character outside space..z and padded to the English length), and every row
   of the table comes back as written, in both languages, at the English length.
3. The transmit lock of the Hacked Edition is still 144-148 and 430-440 MHz and nothing else.

    python3 tests/test_hx_lang.py
"""
import os, re, struct, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hxlang  # noqa: E402

bad = 0


def ok(cond, what):
    global bad
    print(('ok    ' if cond else 'FAIL  ') + what)
    bad += not cond


rows = hxlang.load()
problems = hxlang.check(rows, quiet=True)
for p in problems:
    print('      ' + p)
ok(not problems, 'hacked/idiomas.tsv: %d texts, all fit' % len(rows))

pack = hxlang.pack(rows)
n = struct.unpack_from('<H', pack, 4)[0]
ok(pack[:4] == b'WXLG' and pack[6] == 1 and len(pack) <= 0x7000, 'pack head WXLG v1, %d texts, %d bytes' % (n, len(pack)))


def tr(en, lang):
    """src/main.c tr(), on the pack bytes"""
    e = hxlang.unc(en)
    h, lo, hi = hxlang.fnv(e), 0, n
    while lo < hi:
        mid = (lo + hi) >> 1
        v, o_pt, o_es = struct.unpack_from('<IHH', pack, 16 + mid * 8)
        if v == h:
            o = o_es if lang == 2 else o_pt
            if not o or o >= 0x7000:
                return e
            b = bytearray(pack[o:o + len(e)].ljust(len(e), b'\0'))
            k = 0
            while k < len(e) and 32 <= b[k] <= ord('z'):
                k += 1
            return bytes(b[:k]) + b' ' * (len(e) - k)
        if v < h:
            lo = mid + 1
        else:
            hi = mid
    return e


wrong = 0
for en, pt, es in rows:
    e = hxlang.unc(en)
    for lang, t in ((0, pt), (2, es)):
        got = tr(en, lang)
        want = (hxlang.unc(t) if t else e).ljust(len(e))
        if got != want or len(got) != len(e):
            wrong += 1
            if wrong < 10:
                print('      %r lang %d: %r != %r' % (en, lang, got, want))
ok(not wrong, 'every text looked up as the firmware does, at the English length')
ok(tr('Not a text of the program at all', 0) == b'Not a text of the program at all', 'an unknown text stays English')

src = open(os.path.join(ROOT, 'src', 'main.c'), encoding='latin-1').read()
m = re.search(r'static uint32_t tx_band_ok\(uint32_t f\)\s*\{\s*#if WX_HACKED(.*?)#else', src, re.S)
body = re.sub(r'/\*.*?\*/', '', m.group(1), flags=re.S).strip() if m else ''
ok(body == 'return (f >= 14400000u && f <= 14800000u) || (f >= 43000000u && f <= 44000000u);',
   'transmit lock: 144-148 and 430-440 MHz only')
ok(src.count('tx_band_ok(') == 4, 'tx_band_ok defined once and used where it was in hx1, no new transmit path')

print('%d failed' % bad if bad else 'all passed')
sys.exit(1 if bad else 0)
