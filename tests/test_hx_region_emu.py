#!/usr/bin/env python3
"""Hacked Edition hx3 (HX 9.2) in the emulator (tools/hxemu.py runs the built src/wavex-uv32.bin): Settings > Region,
the warning under the list, OK to confirm, and the transmit lock of each amateur region through the talk button.

    pip install unicorn pillow   (or: uv run --with unicorn --with pillow python3 tests/test_hx_region_emu.py)
    python3 tests/test_hx_region_emu.py
"""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import hxemu  # noqa: E402
bad = 0
def ok(c, what, got=None):
    global bad
    print(('ok    ' if c else 'FAIL  ') + what + ('' if c else '  (got %r)' % (got,)))
    bad += not c
def drawn(r, since):
    return [t for x, y, w, h, t, a in r.texts[since:]]
def word(r, i):
    return struct.unpack('<H', bytes(r.uc.mem_read(0x0801F400 + 2 * i, 2)))[0]

r = hxemu.boot(settle=1)
r.uc.mem_write(0x0801F400, b'\xff' * 1024)
r.uc.mem_write(0x0801F400 + 2 * 241, struct.pack('<H', 1))      # English, so the texts are the source's
r.uc.mem_write(0x0801F400 + 2 * 511, struct.pack('<H', 0x4F46))
r.run(6000)

def tx_try(f_digits):
    r.keys('SIDE1 ' + ' '.join(f_digits))
    r.run(500)
    n = len(r.texts)
    r.ptt = True
    r.run(1500)
    t = drawn(r, n)
    r.ptt = False
    r.run(800)
    r.keys('SIDE1')
    r.run(300)
    return any('ON AIR' in x for x in t), any("CAN'T TRANSMIT" in x for x in t)

on, no = tx_try('145500')
ok(on and not no, 'Brazil (default): 145.500 goes on the air', (on, no))
on, no = tx_try('147000')
ok(on and not no, 'Brazil: 147.000 goes on the air', (on, no))
on, no = tx_try('446000')
ok(no and not on, 'Brazil: 446.000 refused', (on, no))

r.press('OK'); r.press('6'); r.press('9')
n = len(r.texts); r.press('DOWN')
t = drawn(r, n)
ok('Region' in t and 'Brazil' in t, 'Settings shows Region on Brazil', t)
n = len(r.texts); r.press('P2')
t = drawn(r, n)
ok('ITU R1' in t and 'Operate only with your licence' in t, 'P2 picks Region 1 and the warning shows', t)
ok(word(r, 242) == 0xFFFF, 'nothing saved before OK', word(r, 242))
n = len(r.texts); r.press('DOWN'); r.press('UP')
t = drawn(r, n)
ok('Brazil' in t, 'moving away drops the pick: back on Brazil', t)
r.press('P2')
n = len(r.texts); r.press('1'); r.press('9')
t = drawn(r, n)
ok('Brazil' in t and 'ITU R1' not in t, 'a page jump (digit) drops the pick: Region shows Brazil', t)
r.press('DOWN'); r.press('P2'); r.press('BACK'); r.run(500)
n = len(r.texts); r.press('OK'); r.press('6'); r.press('9')
t = drawn(r, n)
ok('Brazil' in t and 'ITU R1' not in t, 'back and Settings again: Region shows Brazil, not the dropped pick', t)
ok(word(r, 242) == 0xFFFF, 'still nothing saved', word(r, 242))
r.press('DOWN')
r.press('P2'); r.press('P2')
n = len(r.texts); r.press('OK')
t = drawn(r, n)
ok(word(r, 242) == 2, 'OK on Region 2 saves it', word(r, 242))
ok('ITU R2' in t and 'Operate only with your licence' not in t, 'after OK the warning goes', t)
r.press('BACK'); r.run(800)
on, no = tx_try('446000')
ok(on and not no, 'Region 2: 446.000 goes on the air (420-450)', (on, no))
on, no = tx_try('223500')
ok(on and not no, 'Region 2: 223.500 goes on the air (222-225)', (on, no))
on, no = tx_try('462562')
ok(no and not on, 'Region 2: 462.5625 (GMRS) refused', (on, no))
on, no = tx_try('150000')
ok(no and not on, 'Region 2: 150.000 refused', (on, no))

r.press('OK'); r.press('6'); r.press('9'); r.press('DOWN')
r.press('P1'); r.press('OK')
ok(word(r, 242) == 1, 'P1 then OK: Region 1 saved', word(r, 242))
r.press('BACK'); r.run(800)
on, no = tx_try('147000')
ok(no and not on, 'Region 1: 147.000 refused (2 m is 144-146)', (on, no))
on, no = tx_try('145500')
ok(on and not no, 'Region 1: 145.500 goes on the air', (on, no))

print('%d failed' % bad if bad else 'region_emu: all passed')
sys.exit(1 if bad else 0)
