#!/usr/bin/env python3
"""wx.py: talks to a Baofeng UV-32 over the programming cable, no browser needed.

Hacked Edition tool (by PU2TQF). Same protocol as the WaveX web pages (docs/HARDWARE.md):
  flash   the update loader (AA 42 ... EF frames, 1024-byte blocks, KDHT/RBGI scrambling)
  link    the WaveX 8.5+ link (5A A5 frames): hello, version, read, erase, write, theme, finish

  python3 tools/wx.py --port /dev/cu.usbserial-120 flash fw.bin [--tx-factory] [--hide N,N]
  python3 tools/wx.py --port P info
  python3 tools/wx.py --port P backup out.bin [--start 0 --size 0x200000]
  python3 tools/wx.py --port P channels list.csv [--zones "A,B,..."] [--no-extra]
  python3 tools/wx.py --port P studio hacked/studio.json [--call YOURCALL]
  python3 tools/wx.py --port P picture boot.png
  python3 tools/wx.py --port P theme 5
  python3 tools/wx.py --port P voice hacked/voz-ptbr.bin       (Hacked Edition voice, 0x1B8000)
  python3 tools/wx.py --port P lang idiomas-hx.lng             (Hacked Edition hx2 languages, 0x1F9000)

Needs pyserial (and Pillow for picture).
"""
import argparse
import csv
import json
import os
import struct
import sys
import time

import serial

BAUD = 115200
PKG = 1024
MAX_BLOCKS = 120
KEYS = {1: b'KDHT', 2: b'RBGI'}
BASE = dict(PIC=0x180000, STU=0x1A6000, SAX=0x1A8000, RPX=0x1B0000, LOG=0x170000, CHX=0x1F0000, ZON=0x1F8000)
TONES = [67.0, 69.3, 71.9, 74.4, 77.0, 79.7, 82.5, 85.4, 88.5, 91.5, 94.8, 97.4, 100.0, 103.5, 107.2, 110.9,
         114.8, 118.8, 123.0, 127.3, 131.8, 136.5, 141.3, 146.2, 151.4, 156.7, 159.8, 162.2, 165.5, 167.9,
         171.3, 173.8, 177.3, 179.9, 183.5, 186.2, 189.9, 192.8, 196.6, 199.5, 203.5, 206.5, 210.7, 218.1,
         225.7, 229.1, 233.6, 241.8, 250.3, 254.1]


def crc16(data):
    c = 0
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def say(*a):
    print(*a, flush=True)


class Port:
    def __init__(self, name):
        self.s = serial.Serial(name, BAUD, timeout=0.02)
        try:
            self.s.dtr = True
            self.s.rts = True
        except Exception:  # noqa: BLE001
            pass
        self.buf = bytearray()

    def write(self, b):
        self.s.write(bytes(b))

    def _fill(self, ms):
        end = time.monotonic() + ms / 1000
        while time.monotonic() < end:
            got = self.s.read(4096)
            if got:
                self.buf += got
                return True
        return False

    def read(self, n, ms):
        end = time.monotonic() + ms / 1000
        while len(self.buf) < n:
            left = end - time.monotonic()
            if left <= 0:
                break
            self._fill(left * 1000)
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out

    def take_all(self):
        self._fill(1)
        out = bytes(self.buf)
        self.buf.clear()
        return out

    def drain(self, ms):
        time.sleep(ms / 1000)
        return self.take_all()


# ---------------------------------------------------------------------------- the update loader
def pack_frame(cmd, arg, data):
    body = bytes([cmd, arg, (len(data) >> 8) & 255, len(data) & 255]) + bytes(data)
    c = crc16(body)
    return b'\xAA' + body + bytes([c >> 8, c & 255, 0xEF])


def scramble(block, k, n):
    count = 5 if n < 2 else n
    if k < 2 or k >= count - 2 or k % 3 == 0:
        return block
    key = KEYS[k % 3]
    for i, b in enumerate(block):
        q = key[i & 3]
        if b not in (0, 0xFF, q, q ^ 0xFF):
            block[i] = b ^ q
    return block


def loader_frame(p, ms):
    """The loader's 8-byte answer (AA cmd status 00 00 crc crc EF). The K-plug cable echoes what we send, so
    anything that is not a valid answer (or is an answer with status 00, i.e. our own frame) is skipped."""
    end = time.monotonic() + ms / 1000
    win = bytearray()
    while time.monotonic() < end:
        b = p.read(1, max(1, (end - time.monotonic()) * 1000))
        if not b:
            continue
        win += b
        if len(win) > 8:
            del win[0]
        if len(win) == 8 and win[0] == 0xAA and win[7] == 0xEF and not win[3] and not win[4] \
                and crc16(win[1:5]) == (win[5] << 8 | win[6]) and win[2] != 0:
            return win[1], win[2]
    return None


def loader_cmd(p, name, cmd, arg, data, ms, tries):
    frame = pack_frame(cmd, arg, data)
    st = None
    for i in range(tries):
        p.take_all()
        p.write(frame)
        r = loader_frame(p, ms)
        st = r[1] if r and r[0] == cmd else None
        if st is not None and st != 0xE1:
            return st
        if i < tries - 1:
            p.drain(250)
    return st


def catch_loader(p, max_ms):
    frame = pack_frame(0x42, 0, b'')
    t0 = time.monotonic()
    tail = bytearray()
    while (time.monotonic() - t0) * 1000 < max_ms:
        p.write(frame)
        got = p.read(4096, 30) + p.take_all()
        if not got:
            continue
        tail += got
        for i in range(len(tail) - 7):
            if tail[i] == 0xAA and tail[i + 1] == 0x42 and not tail[i + 3] and not tail[i + 4] and tail[i + 7] == 0xEF \
                    and crc16(tail[i + 1:i + 5]) == (tail[i + 5] << 8 | tail[i + 6]) and tail[i + 2] != 0:
                p.drain(120)
                return tail[i + 2]
        tail = tail[-7:]
    return None


def patch_cfg(img, hide=0, flags=0):
    """The build choices block ("WXCF"): apps left off the app screen and flags (1 listen only, 2 factory TX range)."""
    at = img.find(b'WXCF')
    if at < 0 or img.find(b'WXCF', at + 1) >= 0:
        raise SystemExit('WXCF block not found exactly once')
    struct.pack_into('<II', img, at + 4, hide, flags)
    return img


def cmd_flash(a):
    img = bytearray(open(a.bin, 'rb').read())
    sp, entry = struct.unpack_from('<II', img, 0)
    if (sp & 0x2FFE0000) != 0x20000000 or not entry & 1 or len(img) > PKG * MAX_BLOCKS:
        raise SystemExit('this does not look like a UV-32 program')
    hide = sum(1 << int(x) for x in a.hide.split(',')) if a.hide else 0
    patch_cfg(img, hide, (2 if a.tx_factory else 0) | (1 if a.listen_only else 0))
    p = Port(a.port)
    say('looking for the radio (turn it off and on now if it is already on)...')
    st = catch_loader(p, 8000)
    if st is None:
        say('turn the radio OFF, wait two seconds, then turn it ON normally')
        st = catch_loader(p, a.wait * 1000)
    if st is None:
        raise SystemExit('the loader never answered')
    say(f'loader answered {st:02x}')
    n = (len(img) + PKG - 1) // PKG
    if loader_cmd(p, 'greeting', 0x01, 0, b'BOOTLOADER', 2000, 3) != 0x06:
        raise SystemExit('greeting refused')
    if loader_cmd(p, 'count', 0x04, 0, bytes([n]), 2000, 3) != 0x06:
        raise SystemExit('count refused')
    for k in range(n):
        block = bytearray(b'\xFF' * PKG)
        chunk = img[k * PKG:(k + 1) * PKG]
        block[:len(chunk)] = chunk
        scramble(block, k, n)
        stored = unanswered = False
        for _ in range(4):
            st = loader_cmd(p, f'block {k}', 0x03, k, block, 6000, 1)
            if st == 0x06 or (st == 0xE2 and unanswered):
                stored = True
                break
            if st is None:
                unanswered = True
            elif st not in (0xE3, 0xE1):
                raise SystemExit(f'block {k} refused {st:02x}')
            p.drain(250)
        if not stored:
            raise SystemExit(f'block {k} not stored')
        print(f'\r  block {k + 1}/{n}', end='', flush=True)
    print()
    loader_cmd(p, 'finish', 0x45, 0, b'', 700, 1)
    say('loaded; waiting for the program...')
    text, end = '', time.monotonic() + 8
    while time.monotonic() < end:
        got = p.read(4096, 200)
        text += ''.join(chr(b) for b in got if 0x20 <= b < 0x7F or b == 10)
        if 'chip ' in text:
            break
    lines = [ln[ln.rfind('#') + 1:].strip() for ln in text.splitlines() if '#' in ln]
    for ln in lines[:12]:
        say('  radio:', ln)
    say('OK, running' if any(ln.startswith('chip ') for ln in lines) else 'loaded (no ready line heard; check the screen)')


# ---------------------------------------------------------------------------- the WaveX link
class Link:
    def __init__(self, port):
        self.p = Port(port)
        self.ver = (8, 4)
        self.chip = 0
        hello = None
        for _ in range(24):
            self.p.take_all()
            self.p.write(b'\xFF' * 2048)                  # the knock: 8.5+ opens the link by itself
            self.p.write(self._build('H', 0, b''))
            if self.p.read(1, 1200) == b'\x06':
                r = self.p.read(4, 500)
                if len(r) == 4:
                    hello = r
                    break
        if not hello:
            raise SystemExit('no answer: radio on, home screen, cable in?')
        self.chip = hello[0] << 16 | hello[1] << 8 | hello[2]
        self.status = hello[3]
        last = -1
        while True:
            time.sleep(0.25)
            got = self.p.take_all()
            if not got:
                break
        v = self.frame('V', 0, b'', 600, 7)
        if v and 8 <= v[0] < 30:
            self.ver, self.caps, self.nchan = (v[0], v[1]), v[2], v[3] | v[4] << 8

    @staticmethod
    def _build(cmd, addr, data):
        body = bytes([ord(cmd), addr >> 16 & 255, addr >> 8 & 255, addr & 255, len(data) >> 8, len(data) & 255]) + bytes(data)
        c = crc16(body)
        return b'\x5A\xA5' + body + bytes([c >> 8, c & 255])

    def frame(self, cmd, addr, data, ms=600, more=0):
        f = self._build(cmd, addr, data)
        for _ in range(3):
            self.p.take_all()
            self.p.write(f)
            a = self.p.read(1, ms)
            if a == b'\x06':
                if not more:
                    return b''
                rest = self.p.read(more, 800)
                if len(rest) == more:
                    return rest
                continue
            if a == b'\x15':
                why = self.p.read(1, 300).decode(errors='replace')
                if why == 'C':
                    continue
                raise SystemExit(f'radio refused {cmd} at {addr:06x}: {why}')
        return None

    def read(self, addr, n, prog=None):
        out = bytearray()
        a = 0
        while a < n:
            k = min(256, n - a)
            for _ in range(4):
                r = self.frame('R', addr + a, bytes([k >> 8, k & 255]), 800, k + 2)
                if r and crc16(r[:k]) == (r[k] << 8 | r[k + 1]):
                    out += r[:k]
                    break
            else:
                raise SystemExit(f'read stopped at {addr + a:06x}')
            a += k
            if prog:
                prog(a, n)
        return bytes(out)

    def erase(self, addr):
        if self.frame('E', addr, b'', 2500) is None:
            raise SystemExit(f'erase {addr:06x} failed')

    def write_block(self, base, img, whole=None):
        """Erase, write every page, the 16-byte head last (a cut transfer leaves no valid block)."""
        sectors = -(-(whole or len(img)) // 4096)
        for s in range(sectors):
            self.erase(base + s * 4096)
        pages = -(-len(img) // 256)
        for pg in range(pages):
            lo = 16 if pg == 0 else pg * 256
            hi = min(len(img), (pg + 1) * 256)
            if hi > lo and self.frame('W', base + lo, img[lo:hi], 1200) is None:
                raise SystemExit(f'write stopped at page {pg}')
            print(f'\r  {pg + 1}/{pages}', end='', flush=True)
        print()
        if self.frame('W', base, img[:16], 1200) is None:
            raise SystemExit('could not write the head')

    def write_raw(self, base, data):
        for s in range(-(-len(data) // 4096)):
            self.erase(base + s * 4096)
        pages = -(-len(data) // 256)
        for pg in range(pages):
            if self.frame('W', base + pg * 256, data[pg * 256:(pg + 1) * 256], 1200) is None:
                raise SystemExit(f'write stopped at page {pg}')
            print(f'\r  {pg + 1}/{pages}', end='', flush=True)
        print()

    def finish(self):
        try:
            self.frame('Q', 0, b'', 600)
        except SystemExit:
            pass


def cmd_info(a):
    lk = Link(a.port)
    say(f'chip id {lk.chip:06x} status {lk.status:02x}; WaveX {lk.ver[0]}.{lk.ver[1]}; caps {getattr(lk, "caps", "?")}; '
        f'channels {getattr(lk, "nchan", "?")}')
    for name, base in BASE.items():
        say(f'  {name} {base:06x}: {lk.read(base, 16).hex(" ")}')
    lk.finish()


def cmd_backup(a):
    lk = Link(a.port)
    t0 = time.monotonic()
    data = lk.read(a.start, a.size, lambda d, n: print(f'\r  {d // 1024}/{n // 1024} KB  {d / max(1, time.monotonic() - t0) / 1024:.1f} KB/s', end='', flush=True))
    print()
    open(a.out, 'wb').write(data)
    say(f'saved {len(data)} bytes to {a.out}')
    lk.finish()


# ---------------------------------------------------------------------------- channels
def tone_no(hz):
    try:
        v = float(hz)
    except ValueError:
        return 0
    best = min(range(50), key=lambda i: abs(TONES[i] - v))
    return best + 1 if abs(TONES[best] - v) < 0.7 else 0


def chan_from_row(r, num):
    mhz = float(r['Frequency'])
    if not 100 <= mhz < 600:
        return None
    f = round(mhz * 1e5)
    d, off = r.get('Duplex', ''), float(r.get('Offset') or 0)
    shift = round(off * 1e5) if d == '+' else -round(off * 1e5) if d == '-' else 0
    if d == 'split' and off > 0:
        shift = round(off * 1e5) - f
    mode = r.get('Tone', '')
    tone = flags = dcs = 0
    if mode == 'Tone':
        tone = tone_no(r['rToneFreq'])
        flags |= 8                                    # receives: nothing (open squelch), says so
    elif mode == 'TSQL':
        tone = tone_no(r['cToneFreq'])
        flags |= 8
        dcs |= tone << 9
    elif mode == 'DTCS':
        code = int(r['DtcsCode'], 8)
        flags |= 4 | 8 | 16
        dcs = code
    if r.get('Skip') == 'S':
        flags |= 1
    if d == 'off':
        flags |= 2
    pw = (r.get('Power') or '').lower()
    pbits = 1 if 'low' in pw else 2 if 'mid' in pw else 3 if 'high' in pw else 0
    air = 108 <= mhz < 137 or 225 <= mhz < 400
    m = r.get('Mode', 'FM')
    mbits = 0 if (m == 'FM' and air) else {'FM': 1, 'NFM': 2, 'AM': 3, 'USB': 4}.get(m, 0)
    zone = int(r.get('Zone') or 0)
    name = ''.join(ch if 0x20 <= ord(ch) < 0x7F else '?' for ch in (r.get('Name') or '').replace(';', ','))[:11]
    return dict(num=num, f=f, shift=shift, tone=tone, flags=flags, dcs=dcs, name=name, zone=zone, mp=pbits | mbits << 2)


EXTRA = [('ISS VOICE', 145.800, 3), ('ISS APRS', 145.825, 3), ('ISS RPT DN', 437.800, 3), ('SO-50 DN', 436.795, 3)]


def chx_image(chans):
    out = bytearray(16 + 28 * len(chans))
    out[:8] = b'CHXB' + struct.pack('<I', len(chans))
    for i, c in enumerate(chans):
        o = 16 + 28 * i
        struct.pack_into('<IiHHBB', out, o, c['f'], c['shift'], c['num'], c['dcs'], c['tone'], c['flags'])
        nm = c['name'].encode('ascii')
        out[o + 14:o + 14 + len(nm)] = nm
        out[o + 26] = c['zone']
        out[o + 27] = c['mp']
    return bytes(out)


def zone_image(names):
    out = bytearray(4 + 15 * 12)
    out[:4] = b'WXZN'
    for i, z in enumerate(names[:15]):
        b = z.encode('ascii', 'replace')[:11]
        out[4 + 12 * i:4 + 12 * i + len(b)] = b
    return bytes(out)


def cmd_channels(a):
    rows = list(csv.DictReader(open(a.csv, newline='')))
    chans = []
    for r in rows:
        c = chan_from_row(r, len(chans) + 1)
        if c:
            chans.append(c)
    if not a.no_extra:
        have = {c['f'] for c in chans}
        for name, mhz, fl in EXTRA:
            if round(mhz * 1e5) not in have:
                chans.append(dict(num=len(chans) + 1, f=round(mhz * 1e5), shift=0, tone=0, flags=fl, dcs=0, name=name, zone=0, mp=0))
    if len(chans) > 1000:
        raise SystemExit(f'{len(chans)} channels: 1000 at most')
    say(f'{len(chans)} channels')
    img = chx_image(chans)
    if a.dry:
        open(a.dry, 'wb').write(img)
        return
    lk = Link(a.port)
    say(f'WaveX {lk.ver[0]}.{lk.ver[1]}')
    head = lk.read(BASE['CHX'], 16)
    if head[:4] not in (b'CHXB', b'\xFF' * 4):
        raise SystemExit(f'channel area holds something else: {head.hex()}')
    lk.write_block(BASE['CHX'], img)
    if a.zones:
        lk.write_block(BASE['ZON'], zone_image(a.zones.split(',')))
    back = lk.read(BASE['CHX'], len(img))
    say('read back identical' if back == img else 'READ BACK DIFFERS')
    lk.finish()


# ---------------------------------------------------------------------------- Studio
def rgb565(hexcol):
    h = hexcol.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3


COLOUR_ORDER = ['background', 'topbar', 'cards', 'text', 'dim', 'highlight', 'green', 'red', 'cyan', 'blue', 'yellow',
                'meter_empty', 'orange', 'purple', 'groups', 'topband', 'chosen', 'accent']


def studio_image(s):
    b = bytearray(0xDA)
    b[:4] = b'WXST'
    b[4] = 1
    flags = (1 if s.get('colours') else 0) | (2 if s.get('picture') else 0) | (4 if s.get('call') or s.get('line2') else 0)
    b[5] = flags
    b[6] = s.get('id_minutes', 0)
    tune, roger, chime = s.get('tune', [])[:16], s.get('roger', [])[:8], s.get('chime', [])[:8]
    b[7], b[8], b[9] = len(tune), len(roger), len(chime)
    for i, k in enumerate(s.get('keys', [0, 0, 0, 0])[:4]):
        b[10 + i] = k
    for i, name in enumerate(COLOUR_ORDER):
        struct.pack_into('<H', b, 0x10 + 2 * i, rgb565(s['colours'][name]) if s.get('colours') else 0)
    call = s.get('call', '').encode('ascii')[:11]
    b[0x34:0x34 + len(call)] = call
    l2 = s.get('line2', '').encode('ascii')[:23]
    b[0x40:0x40 + len(l2)] = l2
    for off, notes in ((0x58, tune), (0x98, roger), (0xB8, chime)):
        for i, (hz, ms) in enumerate(notes):
            struct.pack_into('<HH', b, off + 4 * i, hz, ms)
    struct.pack_into('<H', b, 0xD8, crc16(b[:0xD8]))
    return bytes(b)


def cmd_studio(a):
    s = json.load(open(a.json))
    if a.call is not None:                         # your own call sign, without editing the file (hacked/studio.json has none)
        s['call'] = a.call.strip().upper()
    if a.line2 is not None:
        s['line2'] = a.line2
    img = studio_image(s)
    lk = Link(a.port)
    lk.write_block(BASE['STU'], img)
    back = lk.read(BASE['STU'], len(img))
    say('studio read back identical' if back == img else 'STUDIO READ BACK DIFFERS')
    if a.theme is not None:
        lk.frame('T', 0, bytes([a.theme]), 1500)
    lk.finish()


def picture_bytes(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    if im.size != (240, 320):
        im = im.resize((240, 320))
    out = bytearray()
    for r, g, b in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        v = (r >> 3) << 11 | (g >> 2) << 5 | b >> 3
        out += bytes([v >> 8, v & 255])
    return bytes(out)


def cmd_picture(a):
    data = picture_bytes(a.png)
    lk = Link(a.port)
    lk.write_raw(BASE['PIC'], data)
    back = lk.read(BASE['PIC'], 4096)
    say('picture start reads back identical' if back == data[:4096] else 'PICTURE READ BACK DIFFERS')
    lk.finish()


def cmd_theme(a):
    lk = Link(a.port)
    lk.frame('T', 0, bytes([a.n]), 1500)
    lk.finish()


# ---------------------------------------------------------------------------- satellites and repeaters
def locator(loc):
    """Maidenhead locator → (lat, lon), centre of the square."""
    loc = loc.strip()
    lon = (ord(loc[0].upper()) - 65) * 20 - 180 + int(loc[2]) * 2
    lat = (ord(loc[1].upper()) - 65) * 10 - 90 + int(loc[3])
    if len(loc) >= 6:
        lon += (ord(loc[4].lower()) - 97) * 5 / 60 + 2.5 / 60
        lat += (ord(loc[5].lower()) - 97) * 2.5 / 60 + 1.25 / 60
    else:
        lon, lat = lon + 1, lat + 0.5
    return lat, lon


def read_tles(paths):
    out = {}
    for path in paths:
        lines = [ln.rstrip() for ln in open(path) if ln.strip()]
        for i in range(len(lines) - 2):
            if lines[i + 1].startswith('1 ') and lines[i + 2].startswith('2 '):
                out[lines[i].strip()] = (lines[i + 1], lines[i + 2])
                out[int(lines[i + 2][2:7])] = (lines[i + 1], lines[i + 2])
    return out


def passes_for(sat, lat, lon, alt_m, t0, days, min_el):
    """Passes of one satellite: rise, duration, max elevation, 9 points (az, el, range rate m/s). sgp4 + topocentric."""
    import math
    from sgp4.api import Satrec, jday
    rec = Satrec.twoline2rv(*sat['tle'])
    a, f = 6378.137, 1 / 298.257223563
    e2 = f * (2 - f)
    la, lo = math.radians(lat), math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    h = alt_m / 1000
    obs = ((N + h) * math.cos(la) * math.cos(lo), (N + h) * math.cos(la) * math.sin(lo), (N * (1 - e2) + h) * math.sin(la))

    def gmst(jd):
        t = (jd - 2451545.0) / 36525
        g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3
        return math.radians((g % 86400) / 240)

    def look(unix):
        jd, fr = jday(1970, 1, 1, 0, 0, 0)
        fr += unix / 86400
        err, r, _ = rec.sgp4(jd, fr)
        if err:
            return None
        g = gmst(jd + fr)
        x = r[0] * math.cos(g) + r[1] * math.sin(g)
        y = -r[0] * math.sin(g) + r[1] * math.cos(g)
        z = r[2]
        dx, dy, dz = x - obs[0], y - obs[1], z - obs[2]
        sl, cl, so, co = math.sin(la), math.cos(la), math.sin(lo), math.cos(lo)
        e = -so * dx + co * dy
        n = -sl * co * dx - sl * so * dy + cl * dz
        up = cl * co * dx + cl * so * dy + sl * dz
        rng = math.sqrt(dx * dx + dy * dy + dz * dz)
        return (math.degrees(math.atan2(e, n)) + 360) % 360, math.degrees(math.asin(up / rng)), rng

    def el(t):
        v = look(t)
        return v[1] if v else -90

    def cross(a, b):
        for _ in range(20):
            m = (a + b) / 2
            if (el(a) > 0) == (el(m) > 0):
                a = m
            else:
                b = m
        return (a + b) / 2

    out, end = [], t0 + days * 86400
    prev, rise, t = el(t0), (t0 if el(t0) > 0 else None), t0 + 20
    while t <= end:
        e = el(t)
        if prev <= 0 < e:
            rise = cross(t - 20, t)
        elif prev > 0 >= e and rise is not None:
            st = cross(t - 20, t)
            dur = st - rise
            pts = []
            for i in range(9):
                ts = rise + dur * i / 8
                az, elv, _ = look(ts)
                rr = (look(ts + 0.5)[2] - look(ts - 0.5)[2]) * 1000
                pts.append((az, max(0.0, elv), rr))
            mx = max(el(x) for x in range(int(rise), int(st) + 1, 5))
            if mx >= min_el and 60 <= dur < 65000:
                out.append(dict(t=round(rise), dur=round(dur), max=mx, pts=pts))
            rise = None
        prev = e
        t += 20
    return out


def sax_image(sats, lat, lon, t0, days, min_el, alt_m=0):
    sats = sats[:16]
    allp = []
    for i, s in enumerate(sats):
        for p in passes_for(s, lat, lon, alt_m, t0, days, min_el):
            p['sat'] = i
            allp.append(p)
    allp.sort(key=lambda p: p['t'])
    allp = allp[:890]
    out = bytearray(400 + 36 * len(allp))
    out[:4] = b'SAXB'
    struct.pack_into('<IHH', out, 4, int(t0), len(allp), len(sats))
    for i, s in enumerate(sats):
        o = 16 + 24 * i
        nm = s['name'][:7].encode('ascii')
        out[o:o + len(nm)] = nm
        struct.pack_into('<II', out, o + 8, round(s['down'] * 1e5), round((s.get('up') or 0) * 1e5))
        out[o + 16] = tone_no(s['tone']) if s.get('tone') else 0
        out[o + 17] = {'FM': 1, 'NFM': 2, 'AM': 3, 'USB': 4}.get(s.get('mode', ''), 0)   # Hacked Edition: receive mode
    for i, p in enumerate(allp):
        o = 400 + 36 * i
        struct.pack_into('<IHBB', out, o, p['t'], p['dur'], p['sat'], min(90, round(p['max'])))
        for j, (az, elv, rr) in enumerate(p['pts']):
            out[o + 8 + j] = round(az / 2) % 180
            out[o + 17 + j] = min(90, round(elv))
            struct.pack_into('<b', out, o + 26 + j, max(-127, min(127, round(rr / 60))))
    return bytes(out), allp


def cmd_sat(a):
    cfg = json.load(open(a.json))
    tles = read_tles([os.path.expanduser(x) for x in cfg['tle_files']])
    sats = []
    for s in cfg['satellites']:
        key = s.get('norad') or s['tle_name']
        if key not in tles:
            say(f"  no TLE for {s['name']} ({key}), left out")
            continue
        sats.append(dict(s, tle=tles[key]))
    lat, lon = locator(cfg['locator']) if cfg.get('locator') else (cfg['lat'], cfg['lon'])
    t0 = a.t0 if a.t0 is not None else time.time() - 600
    img, passes = sax_image(sats, lat, lon, t0, a.days, a.min_el, cfg.get('alt_m', 0))
    say(f'{len(sats)} satellites, {len(passes)} passes over {a.days} days from {lat:.3f},{lon:.3f}')
    for p in passes[:12]:
        say(f"  {time.strftime('%d/%m %H:%M', time.localtime(p['t']))}  {sats[p['sat']]['name']:8} max {p['max']:4.1f}°  {p['dur'] // 60} min")
    if a.dry:
        open(a.dry, 'wb').write(img)
        return
    lk = Link(a.port)
    lk.write_block(BASE['SAX'], img, 0x8000)
    back = lk.read(BASE['SAX'], len(img))
    say('satellites read back identical' if back == img else 'SATELLITES READ BACK DIFFERS')
    lk.finish()


def cmd_repeaters(a):
    rows = list(csv.DictReader(open(a.csv, newline='')))
    keep = []
    for r in rows:
        f = round(float(r['rx']) * 1e5)
        sh = round(float(r['tx']) * 1e5) - f
        nm = r['call'].upper()[:6].encode('ascii', 'replace')
        keep.append((f, sh, round(float(r['lat']) * 600000), round(float(r['lon']) * 600000), tone_no(r['tone']) if r['tone'] else 0, nm))
    keep.sort()
    keep = keep[:4000]
    img = bytearray(16 + 24 * len(keep))
    img[:8] = b'RPXB' + struct.pack('<I', len(keep))
    for i, (f, sh, la, lo, tn, nm) in enumerate(keep):
        o = 16 + 24 * i
        struct.pack_into('<IiiiBB', img, o, f, sh, la, lo, tn, 0)
        img[o + 18:o + 18 + len(nm)] = nm
    say(f'{len(keep)} repeaters')
    lk = Link(a.port)
    lk.write_block(BASE['RPX'], bytes(img))
    back = lk.read(BASE['RPX'], len(img))
    say('repeaters read back identical' if back == bytes(img) else 'REPEATERS READ BACK DIFFERS')
    lk.finish()


def cmd_voice(a):
    img = open(a.bin, 'rb').read()
    if img[:4] != b'UVV1' or 0x1B8000 + len(img) > 0x1F0000:
        raise SystemExit('not a voice pack for 0x1B8000 (hacked/voz.py makes one)')
    say(f'voice: {struct.unpack_from("<I", img, 4)[0]} words, {len(img)} bytes')
    lk = Link(a.port)
    lk.write_block(0x1B8000, img)
    back = lk.read(0x1B8000, len(img))
    say('voice read back identical' if back == img else 'VOICE READ BACK DIFFERS')
    lk.finish()


def cmd_lang(a):
    """Hacked Edition hx2: the Portuguese and Spanish words of the screen (tools/hxlang.py pack) at 0x1F9000"""
    img = open(a.bin, 'rb').read()
    if img[:4] != b'WXLG' or img[6] != 1 or len(img) > 0x7000:
        raise SystemExit('not a language pack for 0x1F9000 (tools/hxlang.py pack makes one)')
    say(f'languages: {struct.unpack_from("<H", img, 4)[0]} texts, {len(img)} bytes')
    lk = Link(a.port)
    lk.write_block(0x1F9000, img)
    back = lk.read(0x1F9000, len(img))
    say('language pack read back identical' if back == img else 'LANGUAGE PACK READ BACK DIFFERS')
    lk.finish()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', default='/dev/cu.usbserial-120')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('flash')
    s.add_argument('bin')
    s.add_argument('--tx-factory', action='store_true', help='allow the factory transmit range 136-174/220-260/400-520')
    s.add_argument('--listen-only', action='store_true')
    s.add_argument('--wait', type=int, default=600, help='seconds to wait for the radio to be switched on')
    s.add_argument('--hide', default='', help='app numbers to leave off the app screen')
    s.set_defaults(fn=cmd_flash)
    s = sub.add_parser('info')
    s.set_defaults(fn=cmd_info)
    s = sub.add_parser('backup')
    s.add_argument('out')
    s.add_argument('--start', type=lambda x: int(x, 0), default=0)
    s.add_argument('--size', type=lambda x: int(x, 0), default=0x200000)
    s.set_defaults(fn=cmd_backup)
    s = sub.add_parser('channels')
    s.add_argument('csv')
    s.add_argument('--zones', default='')
    s.add_argument('--no-extra', action='store_true')
    s.add_argument('--dry', help='only write the chip image to this file')
    s.set_defaults(fn=cmd_channels)
    s = sub.add_parser('studio')
    s.add_argument('json')
    s.add_argument('--theme', type=int, default=5)
    s.add_argument('--call', help='your call sign (start-up screen, CW ID, voice greeting); up to 11 characters')
    s.add_argument('--line2', help="second line under the call sign; up to 23 characters")
    s.set_defaults(fn=cmd_studio)
    s = sub.add_parser('picture')
    s.add_argument('png')
    s.set_defaults(fn=cmd_picture)
    s = sub.add_parser('theme')
    s.add_argument('n', type=int)
    s.set_defaults(fn=cmd_theme)
    s = sub.add_parser('sat', help='work out satellite passes and send them')
    s.add_argument('json')
    s.add_argument('--days', type=float, default=10)
    s.add_argument('--min-el', type=float, default=5)
    s.add_argument('--dry')
    s.add_argument('--t0', type=float, help='start time (Unix); only for tests, the default is now minus 10 minutes')
    s.set_defaults(fn=cmd_sat)
    s = sub.add_parser('repeaters', help='CSV with call,rx,tx,tone,lat,lon')
    s.add_argument('csv')
    s.set_defaults(fn=cmd_repeaters)
    s = sub.add_parser('voice', help='Hacked Edition voice pack (hacked/voz.py) at 0x1B8000')
    s.add_argument('bin')
    s.set_defaults(fn=cmd_voice)
    s = sub.add_parser('lang', help='Hacked Edition language pack (tools/hxlang.py pack) at 0x1F9000')
    s.add_argument('bin')
    s.set_defaults(fn=cmd_lang)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
