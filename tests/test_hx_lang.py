#!/usr/bin/env python3
"""Hacked Edition hx2 host checks (no radio, no serial port):

1. hacked/idiomas.tsv passes tools/hxlang.py check: no translation longer than its English text, only the
   characters the screen fonts have, no two texts of the program with the same key, the pack fits its room.
2. The pack is looked up here exactly as tr() in src/main.c does it (binary search over the FNV-1a keys,
   the text cut at the first character outside space..z and padded to the English length), and every row
   of the table comes back as written, in both languages, at the English length.
3. The transmit lock of the Hacked Edition: only amateur bands of the region chosen (HX 9.2: Brazil by default,
   Region 1, 2, 3), checked region by region: inside, outside, edges and a sweep of the receive range.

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
# HX 9.2: the amateur region (Settings > Region). The table is read from the source and run here as the firmware
# runs it: for each region, inside accepted, outside refused, the edges right, and the whole receive range swept.
tb = re.search(r'static const uint16_t hb\[4\]\[6\] = \{(.*?)\};', body, re.S)
rows4 = [[int(x) for x in re.findall(r'\d+', r)] for r in re.findall(r'\{([^{}]*)\}', tb.group(1))] if tb else []
rows4 = [r + [0] * (6 - len(r)) for r in rows4]
ok(len(rows4) == 4, 'transmit lock: four regions in the table')
ok('const uint16_t *b = hb[hx_reg & 3u];' in body and 'b[i] * 100000u' in body and 'b[i + 1u] * 100000u' in body
   and body.rstrip().endswith('return 0;'), 'transmit lock: the region\'s table, edges included, nothing else')
WANT = [[(144, 148), (430, 440)], [(144, 146), (430, 440)], [(144, 148), (420, 450), (222, 225)], [(144, 148), (430, 440)]]
def fw_ok(reg, f):                                 # tx_band_ok as written: f in 10 Hz
    b = rows4[reg]
    return any(b[i] and b[i] * 100000 <= f <= b[i + 1] * 100000 for i in range(0, 6, 2))
for reg, bands in enumerate(WANT if len(rows4) == 4 else []):
    name = ('Brazil', 'ITU R1', 'ITU R2', 'ITU R3')[reg]
    bad_sweep = sum(fw_ok(reg, f) != any(lo * 100000 <= f <= hi * 100000 for lo, hi in bands)
                    for f in range(1400000, 130000001, 500))
    ok(not bad_sweep, 'transmit lock %s: sweep 14-1300 MHz allows exactly %s (%d wrong)' % (name, bands, bad_sweep))
    for lo, hi in bands:
        ok(fw_ok(reg, lo * 100000) and fw_ok(reg, hi * 100000), '%s: edges %d and %d MHz allowed' % (name, lo, hi))
        ok(not fw_ok(reg, lo * 100000 - 100) and not fw_ok(reg, hi * 100000 + 100), '%s: 1 kHz outside %d-%d refused' % (name, lo, hi))
    for f in (15000000, 15680000, 16255000, 12150000, 40600000, 46256250, 44600625 if reg != 2 else 46256250, 5100000, 9800000):
        ok(not fw_ok(reg, f), '%s: %.5f MHz refused' % (name, f / 1e5))
ok(re.search(r'reg_pick = hx_reg = pg\[511\] == OF_MAGIC && pg\[REG_WORD\] <= 3u \? \(uint8_t\)pg\[REG_WORD\] : 0u;', src)
   is not None, 'region: Brazil when nothing (or something else) was saved')
ok('if (k == K_OK && reg_pick != hx_reg)' in src and 'of_put(REG_WORD, hx_reg = reg_pick);' in src
   and src.count('hx_reg = reg_pick') == 1, 'region: set only by OK on a new one, after the warning')
ok('"Operate only with your licence"' in src and 'reg_pick = hx_reg;' in src, 'region: the warning, and an unconfirmed pick dropped')
ok(src.count('tx_band_ok(') == 4, 'tx_band_ok defined once and used where it was in hx1, no new transmit path')

print('%d failed' % bad if bad else 'all passed')
sys.exit(1 if bad else 0)
