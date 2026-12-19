#!/usr/bin/env python3
"""Hacked Edition emulator: runs the built firmware (src/wavex-uv32.bin) on the PC and draws its screen.

It is the real program, not a mock-up: a Cortex-M0 from the Unicorn engine (pip install unicorn pillow) runs
the image; the screen bus (PB8-15, PC10-12), the keypad matrix, the radio chip's 3-wire bus (signal strength,
squelch), the memory chip on SPI1, the flash controller, SysTick and the clock timers are modelled just enough
for the user interface. Nothing here talks to a radio or a serial port.

    python3 tools/hxemu.py shots OUT_DIR [--lang pt,en,es] [--pack FILE]    # the preview screens as PNG
    python3 tools/hxemu.py fit OUT_DIR [--pack FILE]                         # no text drawn runs past the edge
    python3 tools/hxemu.py shot OUT.png [--keys "OK 6 H:#"]                  # one screen after some keys

Keys for scripts: 0-9 * # OK BACK UP DOWN P1 P2 SIDE0 SIDE1, and PTT (talk button).
Time is virtual: one read of SysTick's flag is one millisecond, so a run takes the same steps every time.
"""
import argparse, os, struct, subprocess, sys

try:
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UcError
    from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_CPU_ARM_CORTEX_M0
except ImportError:
    raise SystemExit('needs the Unicorn engine: pip install unicorn pillow')

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
KEYS = {'BACK': 0, 'OK': 1, '3': 4, '6': 5, '9': 6, '#': 7, '2': 8, '5': 9, '8': 10, '0': 11, '1': 12, '4': 13,
        '7': 14, '*': 15, 'UP': 16, 'DOWN': 17, 'P2': 18, 'P1': 19, 'SIDE0': 0x20, 'SIDE1': 0x21}


def symbols(elf):
    """name -> address of the program's functions and tables (llvm-nm on fw.elf)"""
    for nm in ('llvm-nm', '/opt/homebrew/opt/llvm/bin/llvm-nm', 'nm'):
        try:
            out = subprocess.run([nm, elf], capture_output=True, text=True, check=True).stdout
            break
        except (OSError, subprocess.CalledProcessError):
            continue
    else:
        return {}
    s = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) == 3:
            s.setdefault(p[2], int(p[0], 16))
    return s


class Flash25:
    """the 2 MB memory chip: read, ID, status, write enable, page program, 4 KB erase, sleep and wake"""
    def __init__(s):
        s.m = bytearray(b'\xff' * 0x200000)
        s.cs = False
        s.cmd = []
        s.addr = 0

    def select(s, on):
        if on and not s.cs:
            s.cmd = []
        if not on and s.cs and s.cmd:
            c = s.cmd[0]
            if c == 0x20 and len(s.cmd) >= 4:
                a = (s.cmd[1] << 16 | s.cmd[2] << 8 | s.cmd[3]) & 0x1FF000
                s.m[a:a + 4096] = b'\xff' * 4096
        s.cs = on

    def xfer(s, b):
        s.cmd.append(b)
        c, n = s.cmd[0], len(s.cmd)
        if c == 0x9F:
            return [0, 0xC4, 0x60, 0x15][min(n - 1, 3)] if n > 1 else 0xFF
        if c == 0x05:
            return 0
        if c == 0x03 and n > 4:
            a = (s.cmd[1] << 16 | s.cmd[2] << 8 | s.cmd[3]) + n - 5
            return s.m[a & 0x1FFFFF]
        if c == 0x02 and n > 4:
            a = (s.cmd[1] << 16 | s.cmd[2] << 8 | s.cmd[3])
            a = (a & ~0xFF) | ((a + n - 5) & 0xFF)
            s.m[a & 0x1FFFFF] &= b
        return 0xFF


class Radio:
    def __init__(s, image, elf=None, chip=None):
        s.img = open(image, 'rb').read()
        s.sym = symbols(elf) if elf else {}
        s.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        try:
            s.uc.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M0)
        except Exception:
            pass
        u = s.uc
        u.mem_map(0x08000000, 0x20000)
        u.mem_write(0x08000000, b'\xff' * 0x20000)
        u.mem_write(0x08001000, s.img)
        u.mem_map(0x1FFF0000, 0x10000)
        u.mem_map(0x20000000, 0x4000)
        u.mmio_map(0x40000000, 0x30000, s.rd_per, None, s.wr_per, None)
        u.mmio_map(0x48000000, 0x2000, s.rd_gpio, None, s.wr_gpio, None)
        u.mmio_map(0xE000E000, 0x1000, s.rd_scs, None, s.wr_scs, None)
        s.reg = {}
        s.port = {p: {0x14: 0xFFFF} for p in range(6)}
        s.ms = 0
        s.stop_at = None
        s.fb = bytearray(240 * 320 * 2)
        s.lcd = dict(cmd=0, args=[], x0=0, x1=239, y0=0, y1=319, x=0, y=0, hi=None, wr=1)
        s.key = None
        s.ptt = False
        s.rf = dict(sck=0, scn=1, sda=0, n=0, sh=0, out=0, reg=0, rd=False)
        s.rfreg = {0x67: 0, 0x65: 40, 0x63: 40, 0x0C: 0}
        s.chip = Flash25()
        if chip:
            for a, data in chip.items():
                s.chip.m[a:a + len(data)] = data
        s.uart_out = bytearray()
        s.uart_in = bytearray()
        s.texts = []
        s.adc = 3200
        if 'text' in s.sym:
            u.hook_add(1 << 2, s.on_text, begin=s.sym['text'] & ~1, end=s.sym['text'] & ~1)   # UC_HOOK_CODE
        s.pc = struct.unpack_from('<I', s.img, 4)[0]
        u.reg_write(UC_ARM_REG_SP, struct.unpack_from('<I', s.img, 0)[0])
        s.dead = None

    # ---- text() calls: what is drawn where, for the fit check
    def on_text(s, uc, addr, size, ud):
        r = [uc.reg_read(x) for x in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)]
        f = uc.mem_read(r[0], 16)
        w, h = f[12], f[13]
        st = bytes(uc.mem_read(r[3], 40)).split(b'\0')[0].decode('latin-1')
        s.texts.append((r[1], r[2], w, h, st, r[3]))

    # ---- system control space: SysTick is the clock of this emulator
    def rd_scs(s, uc, off, size, ud):
        if off == 0x10:
            s.ms += 1
            if s.stop_at is not None and s.ms >= s.stop_at:
                uc.emu_stop()
            return 0x10005
        return s.reg.get(0xE000E000 + off, 0)

    def wr_scs(s, uc, off, size, val, ud):
        if off == 0xD0C and (val & 0xFFFF0004) == 0x05FA0004:
            s.dead = 'reset'
            uc.emu_stop()
        s.reg[0xE000E000 + off] = val

    # ---- peripherals
    def tim_cnt(s, base):
        psc = s.reg.get(base + 0x28, 0)
        return (s.ms * 96000 // (psc + 1)) & 0xFFFF

    def rd_per(s, uc, off, size, ud):
        a = 0x40000000 + off
        if a in (0x40000024, 0x40000424, 0x40002024, 0x40014424, 0x40014824):
            return s.tim_cnt(a - 0x24)
        if a == 0x40021000:
            return s.reg.get(a, 0x83) | 0x02020002
        if a == 0x40021004:
            v = s.reg.get(a, 0)
            return (v & ~0xC) | ((v & 3) << 2)
        if a == 0x40021034:
            return s.reg.get(a, 0) | 2
        if a == 0x4002200C:
            return 0x20
        if a == 0x40013008:                       # SPI1 status: ready
            return 3
        if a == 0x4001300C:
            return s.spi_rx
        if a == 0x4001381C:                       # cable port
            return 0xC0 | (0x20 if s.uart_in else 0)
        if a == 0x40013824:
            return s.uart_in.pop(0) if s.uart_in else 0
        if a == 0x4000441C:
            return 0xC0
        if a == 0x40012400:
            return 0xFFF
        if a == 0x40012408:
            return s.reg.get(a, 0) & ~0x80000014
        if a == 0x40012440:
            return s.adc
        return s.reg.get(a, 0)

    spi_rx = 0xFF

    def wr_per(s, uc, off, size, val, ud):
        a = 0x40000000 + off
        if a == 0x4001300C:
            s.spi_rx = s.chip.xfer(val & 0xFF) if s.chip.cs else 0xFF
            return
        if a == 0x40013828:
            s.uart_out.append(val & 0xFF)
            return
        if a == 0x40022010 and val & 0x40 and val & 2:      # erase the page at AR
            p = s.reg.get(0x40022014, 0) & ~0x3FF
            if 0x08000000 <= p < 0x08020000:
                uc.mem_write(p, b'\xff' * 1024)
        s.reg[a] = val

    # ---- ports: the screen bus, keys, the radio chip's wires
    def rd_gpio(s, uc, off, size, ud):
        p, r = off >> 10, off & 0x3FF
        st = s.port[p]
        if r != 0x10:
            return st.get(r, 0)
        v = st.get(0x14, 0xFFFF)
        if p == 0:                                  # A: PA10 talk (low = pressed), PA14 Bluetooth link (low)
            v |= 1 << 10
            if s.ptt:
                v &= ~(1 << 10)
            v &= ~(1 << 14)
        elif p == 1:                                # B: columns PB2-5
            v |= 0x3C
            k = s.key
            if k is not None and k < 0x20:
                row, col = k >> 2, k & 3
                driven = row == 0 or not (st.get(0x14, 0xFFFF) >> (11 + row)) & 1
                if driven:
                    v &= ~(1 << (2 + col))
            v |= 1 << 7
        elif p == 2:                                # C: knob PC8/9 at rest, the radio chip's data PC14
            v |= 0x300
            v = (v & ~(1 << 14)) | ((s.rf['out'] & 1) << 14)
        elif p == 3:
            v |= 4
            if s.key == 0x21:
                v &= ~4
        elif p == 5:
            v |= 0x80
            if s.key == 0x20:
                v &= ~0x80
            v &= ~0x10                              # FM chip: every byte acknowledged
        return v & 0xFFFF

    def wr_gpio(s, uc, off, size, val, ud):
        p, r = off >> 10, off & 0x3FF
        st = s.port[p]
        old = st.get(0x14, 0xFFFF)
        if r == 0x14:
            new = val & 0xFFFF
        elif r == 0x18:
            new = (old | (val & 0xFFFF)) & ~(val >> 16)
        elif r == 0x28:
            new = old & ~(val & 0xFFFF)
        else:
            st[r] = val
            return
        st[0x14] = new & 0xFFFF
        if p == 2:
            s.pins_c(old, new)
        elif p == 0 and (old ^ new) & (1 << 8):
            s.chip.select(not (new >> 8) & 1)

    def pins_c(s, old, new):
        # screen: a byte is taken on the rising edge of WR (PC12) while CS (PC10) is low
        if not (old >> 12) & 1 and (new >> 12) & 1 and not (new >> 10) & 1:
            b = (s.port[1].get(0x14, 0) >> 8) & 0xFF
            s.lcd_byte(b, (new >> 11) & 1)
        # radio chip: PC13 clock, PC14 data, PC15 select
        rf = s.rf
        if (old ^ new) & (1 << 15):
            if not (new >> 15) & 1:
                rf.update(n=0, sh=0, rd=False)
        if not (old >> 13) & 1 and (new >> 13) & 1 and not (new >> 15) & 1:
            if rf['n'] < 8:
                rf['sh'] = (rf['sh'] << 1) | ((new >> 14) & 1)
                rf['n'] += 1
                if rf['n'] == 8:
                    rf['reg'] = rf['sh'] & 0x7F
                    rf['rd'] = bool(rf['sh'] & 0x80)
                    rf['val'] = s.rfreg.get(rf['reg'], 0)
                    rf['sh'] = 0
            else:
                i = rf['n'] - 8
                if rf['rd']:
                    rf['out'] = (rf['val'] >> (15 - i)) & 1 if i < 16 else 0
                else:
                    rf['sh'] = (rf['sh'] << 1) | ((new >> 14) & 1)
                    if i == 15:
                        s.rfreg[rf['reg']] = rf['sh'] & 0xFFFF
                rf['n'] += 1

    def lcd_byte(s, b, dc):
        L = s.lcd
        if not dc:
            L['cmd'], L['args'], L['hi'] = b, [], None
            if b == 0x2C:
                L['x'], L['y'] = L['x0'], L['y0']
            return
        c = L['cmd']
        if c in (0x2A, 0x2B):
            L['args'].append(b)
            if len(L['args']) == 4:
                a0, a1 = L['args'][0] << 8 | L['args'][1], L['args'][2] << 8 | L['args'][3]
                if c == 0x2A:
                    L['x0'], L['x1'] = a0, a1
                else:
                    L['y0'], L['y1'] = a0, a1
        elif c == 0x2C:
            if L['hi'] is None:
                L['hi'] = b
                return
            x, y = L['x'], L['y']
            if x < 240 and y < 320:
                i = (y * 240 + x) * 2
                s.fb[i] = L['hi']
                s.fb[i + 1] = b
            L['hi'] = None
            x += 1
            if x > L['x1']:
                x = L['x0']
                y += 1
            L['x'], L['y'] = x, y

    # ---- running
    def run(s, ms):
        s.stop_at = s.ms + ms
        while s.ms < s.stop_at and not s.dead:
            try:
                s.uc.emu_start(s.pc | 1, 0xFFFFFFFF, count=3_000_000)
            except UcError as e:
                s.dead = '%s at %08x' % (e, s.uc.reg_read(UC_ARM_REG_PC))
            s.pc = s.uc.reg_read(UC_ARM_REG_PC)
            if 'Hang' in s.sym and (s.pc & ~1) in (s.sym['Hang'] & ~1, (s.sym['Hang'] & ~1) + 2):
                s.dead = 'fault (Hang)'
        s.stop_at = None
        if s.dead:
            raise SystemExit('emulator: the program stopped: ' + s.dead)

    def press(s, k, ms=100, after=350):
        s.key = KEYS[k]
        s.run(ms)
        s.key = None
        s.run(after)

    def hold(s, k, ms=1500, after=350):
        s.press(k, ms, after)

    def keys(s, seq):
        for k in seq.split():
            if k.startswith('H:'):
                s.hold(k[2:])
            else:
                s.press(k)

    def cable(s, line):
        s.uart_in += line.encode() + b'\n'

    def png(s, path, scale=2):
        from PIL import Image
        im = Image.new('RGB', (240, 320))
        px = []
        fb = s.fb
        for i in range(0, len(fb), 2):
            v = fb[i] << 8 | fb[i + 1]
            px.append((((v >> 11) & 31) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31))
        im.putdata(px)
        if scale != 1:
            im = im.resize((240 * scale, 320 * scale), Image.NEAREST)
        im.save(path)


def boot(lang=None, pack=None, image=None, elf=None, settle=6000):
    image = image or os.path.join(SRC, 'wavex-uv32.bin')
    elf = elf or os.path.join(SRC, 'fw.elf')
    chip = {}
    if pack:
        chip[0x1F9000] = open(pack, 'rb').read()
    r = Radio(image, elf, chip)
    r.run(settle)
    if lang:
        r.cable('!L' + lang)
    return r


LANGS = {'pt': 0, 'en': 1, 'es': 2}


def tour(out, lang='pt', pack=None, log=None):
    """the screens of the release notes, in one language: home, a signal with its peak, on the air, a refused
    transmission, apps, Settings (the Language row). Returns the texts drawn that run past the screen's edge."""
    r = boot(pack=pack, settle=1)
    # the language as Settings > Language would save it: half-word 241 of the offsets page, magic at 511
    r.uc.mem_write(0x0801F400, b'\xff' * 1024)
    r.uc.mem_write(0x0801F400 + 2 * 241, struct.pack('<H', LANGS[lang]))
    r.uc.mem_write(0x0801F400 + 2 * 511, struct.pack('<H', 0x4F46))
    r.run(6000)
    os.makedirs(out, exist_ok=True)
    shots = []

    def snap(name):
        p = os.path.join(out, '%s-%s.png' % (lang, name))
        r.png(p)
        shots.append(p)
    snap('1-home')
    r.rfreg[0x67], r.rfreg[0x0C] = 260, 2
    r.run(1200)
    r.rfreg[0x67] = 150
    r.run(400)
    snap('2-signal-peak')
    r.rfreg[0x67], r.rfreg[0x0C] = 0, 0
    r.run(800)
    r.ptt = True
    r.run(3000)
    snap('3-on-air')
    r.ptt = False
    r.run(800)
    r.keys('SIDE1 4 5 0 0 0 0')
    r.run(500)
    r.ptt = True
    r.run(1000)
    snap('4-tx-refused')
    r.ptt = False
    r.run(800)
    r.keys('SIDE1')
    r.press('OK')
    snap('5-apps')
    r.press('6')
    snap('6-settings')
    r.press('9')
    snap('7-settings-language')
    r.press('BACK')
    r.run(500)
    over = sorted({(x, y, t) for x, y, w, h, t, a in r.texts if x + len(t) * w > 240 and t.strip()})
    return shots, over


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['shot', 'shots', 'fit'])
    ap.add_argument('out', nargs='?')
    ap.add_argument('--keys', default='')
    ap.add_argument('--pack')
    ap.add_argument('--lang', default='pt,en,es')
    a = ap.parse_args()
    if a.what == 'shot':
        r = boot(pack=a.pack)
        if a.keys:
            r.keys(a.keys)
        r.png(a.out)
        return 0
    bad = 0
    for lg in a.lang.split(','):
        shots, over = tour(a.out or '/tmp/hxemu-fit', lg, a.pack)
        print('%s: %d screens%s' % (lg, len(shots), '' if a.what == 'fit' else ' in ' + (a.out or '')))
        for x, y, t in over:
            print('  past the edge at %d,%d: %r' % (x, y, t))
            bad += 1
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
