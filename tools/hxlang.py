#!/usr/bin/env python3
"""Hacked Edition languages: the Portuguese and Spanish words of the screen, packed for the memory chip.

The firmware draws its own English text; with Settings > Language on Portuguese or Spanish, text() and
ln_str() look each English text up in this pack (32-bit FNV-1a of the English bytes) and draw the
translation, padded with spaces to the English length. The table is hacked/idiomas.tsv: one line per text,
English <TAB> Portuguese <TAB> Spanish, in C notation (\\" \\\\); an empty column keeps the English.

    python3 tools/hxlang.py extract      # new texts from src/main.c into hacked/idiomas.tsv (kept: what is there)
    python3 tools/hxlang.py check        # every translation fits: same length or shorter, letters the fonts have
    python3 tools/hxlang.py pack OUT     # the pack (tools/wx.py lang OUT writes it to the radio at 0x1F9000)

Rules the check enforces (they keep every screen as it is in English):
- a translation is never longer than its English text;
- only the characters the screen fonts have: space to 'z' without accents ({ | } ~ and accents are blank);
- no two different texts of the program share a key; the pack fits its 28 KB.
"""
import re, struct, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
MAIN = os.path.join(ROOT, 'src', 'main.c')
TSV = os.path.join(ROOT, 'hacked', 'idiomas.tsv')
BASE, ROOM = 0x1F9000, 0x7000
OK_CHARS = set(chr(c) for c in range(32, 123))
# never translated: names of the languages themselves, and texts that are not words on the screen
KEEP = {'PT-BR', 'EN', 'ES'}


def fnv(b):
    h = 2166136261
    for c in b:
        h = ((h ^ c) * 16777619) & 0xFFFFFFFF
    return h


def unc(t):
    """C string body -> bytes as the compiler stores them"""
    out, i = bytearray(), 0
    while i < len(t):
        c = t[i]
        if c == '\\' and i + 1 < len(t):
            n = t[i + 1]
            if n == 'x':
                m = re.match(r'[0-9a-fA-F]{1,2}', t[i + 2:])
                out.append(int(m.group(0), 16))
                i += 2 + len(m.group(0))
                continue
            if n in '01234567':
                m = re.match(r'[0-7]{1,3}', t[i + 1:])
                out.append(int(m.group(0), 8) & 0xFF)
                i += 1 + len(m.group(0))
                continue
            out.append({'n': 10, 'r': 13, 't': 9, '0': 0, '\\': 92, '"': 34, "'": 39}.get(n, ord(n)))
            i += 2
            continue
        out += c.encode('latin-1')
        i += 1
    return bytes(out)


def literals(path=MAIN):
    """every string literal of the program (comments left out), with adjacent literals joined"""
    s = open(path, encoding='latin-1').read()
    s = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), s, flags=re.S)
    s = re.sub(r'//[^\n]*', '', s)
    s = re.sub(r'^\s*#\s*(include|error|define\s+FW_VER)[^\n]*', '', s, flags=re.M)
    out = []
    for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"((?:\s*"(?:[^"\\\n]|\\.)*")*)', s):
        body = m.group(1) + ''.join(re.findall(r'"((?:[^"\\\n]|\\.)*)"', m.group(2)))
        ctx = s[max(0, m.start() - 24):m.start()].rstrip()
        out.append((body, ctx))
    return out


def screen_texts():
    """the literals that can be words on the screen: two letters or more, not serial or voice keys"""
    seen = {}
    for body, ctx in literals():
        b = unc(body)
        if len(re.findall(rb'[A-Za-z]', b)) < 2 or len(b) > 32 or any(c < 32 or c > 126 for c in b):
            continue
        if re.search(r'(say|puts_|vx_set|vx_note|vx_say|speak|vc_find|volatile|xn)\s*\(\s*$', ctx):
            continue
        if b'%' in b or re.fullmatch(rb'[0-9a-fA-F+/=]+|[A-Za-z0-9+/]{20,}', b):
            continue                               # assembler, hex digits, base64 alphabets
        if b.decode() in KEEP:
            continue
        seen.setdefault(body, None)
    return list(seen)


def load():
    rows = []
    if os.path.exists(TSV):
        for line in open(TSV, encoding='utf-8').read().split('\n'):
            if not line or line.startswith('# '):
                continue
            p = line.split('\t')
            rows.append((p + ['', '', ''])[:3])
    return rows


def save(rows):
    with open(TSV, 'w', encoding='utf-8') as f:
        f.write('# Hacked Edition: the words of the screen. English (as in src/main.c, C notation) <TAB> Portuguese <TAB> Spanish.\n'
                '# An empty column keeps the English. Never longer than the English; space to z only (no accents). tools/hxlang.py check\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')


def check(rows, quiet=False):
    bad = []
    keys = {}
    for body, ctx in literals():
        b = unc(body)
        keys.setdefault(fnv(b), set()).add(b)
    for k, v in keys.items():
        if len(v) > 1:
            bad.append('two texts share a key: %r' % sorted(v))
    have = set()
    for en, pt, es in rows:
        e = unc(en)
        if en in have:
            bad.append('twice in the table: %r' % en)
        have.add(en)
        if fnv(e) not in keys:
            bad.append('not in the program (gone?): %r' % en)
        for name, t in (('PT', pt), ('ES', es)):
            if not t:
                continue
            u = unc(t)
            if len(u) > len(e):
                bad.append('%s longer than the English (%d > %d): %r -> %r' % (name, len(u), len(e), en, t))
            odd = set(u.decode('latin-1')) - OK_CHARS
            if odd:
                bad.append('%s has characters the fonts lack %r: %r' % (name, ''.join(sorted(odd)), t))
            if e.startswith(b' ') != u.startswith(b' ') and e.strip():
                bad.append('%s moves the leading space: %r -> %r' % (name, en, t))
    data = pack(rows)
    if len(data) > ROOM:
        bad.append('pack too big: %d > %d bytes' % (len(data), ROOM))
    missing = [t for t in screen_texts() if t not in have]
    if not quiet:
        n_pt = sum(1 for r in rows if r[1])
        n_es = sum(1 for r in rows if r[2])
        print('%d texts in the table, %d in Portuguese, %d in Spanish; pack %d of %d bytes' % (len(rows), n_pt, n_es, len(data), ROOM))
        if missing:
            print('%d texts of the program not in the table yet (hxlang.py extract)' % len(missing))
    return bad


def pack(rows):
    ents, strs = [], bytearray()
    pool = {}
    head = 16
    recs = [(fnv(unc(en)), pt, es) for en, pt, es in rows if pt or es]
    recs.sort()
    first = head + 8 * len(recs)

    def put(t):
        if not t:
            return 0
        b = unc(t)
        if b not in pool:
            pool[b] = first + len(strs)
            strs.extend(b + b'\0')
        return pool[b]
    for h, pt, es in recs:
        ents.append(struct.pack('<IHH', h, put(pt), put(es)))
    total = first + len(strs)
    return b'WXLG' + struct.pack('<HBBI4x', len(recs), 1, 2, total) + b''.join(ents) + bytes(strs)


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('extract', 'check', 'pack', 'list'):
        print(__doc__)
        return 2
    rows = load()
    if a[0] == 'extract':
        have = {r[0] for r in rows}
        new = [t for t in screen_texts() if t not in have]
        rows += [[t, '', ''] for t in new]
        save(rows)
        print('%d new texts, %d in all' % (len(new), len(rows)))
        return 0
    if a[0] == 'list':
        for t in screen_texts():
            print(t)
        return 0
    bad = check(rows)
    for b in bad:
        print('FAIL', b)
    if bad:
        return 1
    if a[0] == 'pack':
        data = pack(rows)
        open(a[1], 'wb').write(data)
        print('%s: %d bytes for 0x%06X' % (a[1], len(data), BASE))
    else:
        print('ok')
    return 0


if __name__ == '__main__':
    sys.exit(main())
