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
# HX 9.2: the amateur region (Settings > Region). The hacked body of tx_band_ok is compiled here as it is, with the
# host's C compiler, and run for each region: inside accepted, outside refused, the edges right, and the receive range
# swept at 5 kHz.
import subprocess, tempfile
WANT = [[(144, 148), (430, 440)], [(144, 146), (430, 440)], [(144, 148), (420, 450), (222, 225)], [(144, 148), (430, 440)]]
fw = {}
with tempfile.TemporaryDirectory() as td:
    c = os.path.join(td, 'band.c')
    open(c, 'w').write('#include <stdint.h>\n#include <stdio.h>\nstatic uint8_t hx_reg;\n'
                       'static uint32_t tx_band_ok(uint32_t f) {\n' + body + '\n}\n'
                       'int main(void) { for (hx_reg = 0; hx_reg < 4; hx_reg++) for (uint32_t f = 1400000; f <= 130000000; f += 100)'
                       ' if (tx_band_ok(f) != tx_band_ok(f - 100)) printf("%u %u\\n", (unsigned)hx_reg, (unsigned)f); return 0; }\n')
    exe = os.path.join(td, 'band')
    try:
        subprocess.run(['cc', '-Wall', '-Werror', '-o', exe, c], check=True, capture_output=True)
        out = subprocess.run([exe], check=True, capture_output=True, text=True).stdout.split()
    except (OSError, subprocess.CalledProcessError) as e:
        out = None
        print('      cc: %s' % e)
ok(out is not None, 'transmit lock: the hacked body compiles and runs on the host')
# every change of answer, region by region: rising at lo MHz (first 1 kHz step inside), falling 1 kHz past hi MHz
edges = {}
for i in range(0, len(out or []), 2):
    edges.setdefault(int(out[i]), []).append(int(out[i + 1]))
for reg, bands in enumerate(WANT):
    name = ('Brazil', 'ITU R1', 'ITU R2', 'ITU R3')[reg]
    want = sorted([lo * 100000 for lo, hi in bands] + [hi * 100000 + 100 for lo, hi in bands])
    ok(edges.get(reg, []) == want, 'transmit lock %s: allows exactly %s MHz, edges included, 1 kHz outside refused'
       % (name, ', '.join('%d-%d' % b for b in bands)))
boot = re.search(r'if \(pg\[511\] == OF_MAGIC\) \{(.*?)\n        \}', src, re.S)
ok(boot is not None and 'v = pg[REG_WORD];' in boot.group(1) and 'if (v <= 3u) reg_pick = hx_reg = (uint8_t)v;' in boot.group(1),
   'region: read at start only from our own page and only 0-3; else Brazil (zero)')
ok('if (more > 1u && reg_pick != hx_reg)' in src and 'of_put(REG_WORD, hx_reg = reg_pick);' in src
   and src.count('hx_reg = reg_pick') == 1 and 'menu_change(1u + (k == K_OK));' in src,
   'region: set only by OK on a new one, after the warning (P1/P2 only pick)')
ok('"Operate only with your licence"' in src and 'reg_pick = hx_reg;' in src, 'region: the warning, and an unconfirmed pick dropped')
ok(src.count('tx_band_ok(') == 4, 'tx_band_ok defined once and used where it was in hx1, no new transmit path')

print('%d failed' % bad if bad else 'all passed')
sys.exit(1 if bad else 0)
