#!/usr/bin/env python3
"""Portuguese (Brazil) voice pack of the Hacked Edition, for tools/wx.py voice.

Every word is spoken by the macOS voice (Luciana by default), cut of its silence, made 8000 samples a second
and IMA ADPCM (4 bits, low nibble first, from 0), then indexed as the firmware reads it at VC_INDEX:
"UVV1", count, rate, 0; count entries of key[12] address(u32) samples(u32), sorted by key; the sounds after.
Keys: "D0".."D9" digits, "LA".."LZ" letters (NATO alphabet), lower-case words; the firmware spells what it does not find."""
import array, os, struct, subprocess, sys, tempfile, wave

BASE, TOP, RATE = 0x1B8000, 0x1F0000, 6000
WORDS = {
    **{f'D{d}': w for d, w in enumerate('zero um dois três quatro cinco seis sete oito nove'.split())},
    **dict(zip([f'L{c}' for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'],
               'Alfa Bravo Tchárli Délta Éco Fóxtrot Gólf Rotél Índia Júliet Quílo Líma Máique Novêmber Óscar Papá '
               'Quebéc Romêo Siérra Tângo Iuniform Víctor Uísqui Écsrei Iânqui Zulu'.split())),
    'ponto': 'ponto', 'canal': 'canal', 'memoria': 'memória', 'zona': 'zona', 'todas': 'todas',
    'vfo': 'vê éfe ó', 'auto': 'automático', 'fm': 'éfe ême', 'nfm': 'éfe ême estreito', 'am': 'á ême',
    'usb': 'u ésse bê', 'radio': 'rádio éfe ême', 'varredura': 'varredura',
    'trava': 'teclado travado', 'destrava': 'teclado liberado', 'txno': 'transmissão bloqueada aqui',
    'ocupado': 'canal ocupado', 'msg': 'nova mensagem', 'gpsbusca': 'buscando gê pê ésse', 'tempo': 'tempo esgotado',
    'parado': 'parado', 'nada': 'nenhuma estação', 'pulado': 'canal pulado', 'semoffset': 'sem deslocamento aqui',
    'satelite': 'Atenção: satélite em dois minutos.', 'bemvindo': 'Bem-vindo,', 'slava': 'Slava Ukraíni! Glória à Ucrânia.', 'sos': 'Emergência! S O S ativado. Enviando posição.', 'sosoff': 'Emergência cancelada.', 'no': 'nenhuma', 'messages': 'mensagem',
    # BAND app, in the order of bands[] (bda = first)
    'bda': 'dois metros', 'bdb': 'setenta centímetros', 'bdc': 'satélite, dois metros',
    'bdd': 'satélite, setenta centímetros', 'bde': 'aviação', 'bdf': 'aviação militar', 'bdg': 'marítimo',
    'bdh': 'pê ême érre', 'bdi': 'éfe érre ésse', 'bdj': 'radiossondas', 'bdk': 'satélite meteorológico',
    'bdl': 'serviço, vê agá éfe', 'bdm': 'serviço, u agá éfe',
}

STEP = [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDX = [-1, -1, -1, -1, 2, 4, 6, 8]


def speech(text, voice, rate):
    with tempfile.TemporaryDirectory() as d:
        aif, wav = os.path.join(d, 'a.aiff'), os.path.join(d, 'a.wav')
        subprocess.run(['say', '-v', voice, '-r', str(rate), '-o', aif, text], check=True)
        subprocess.run(['afconvert', '-f', 'WAVE', '-d', f'LEI16@{RATE}', '-c', '1', aif, wav], check=True)
        with wave.open(wav) as w:
            s = array.array('h', w.readframes(w.getnframes()))
    gate = max(300, max(abs(x) for x in s) // 25)
    a = next((i for i, x in enumerate(s) if abs(x) > gate), 0)
    b = len(s) - next((i for i, x in enumerate(reversed(s)) if abs(x) > gate), 0)
    s = s[max(0, a - 80):min(len(s), b + 240)]
    k = 29000 / max(1, max(abs(x) for x in s))
    return [int(x * k) for x in s]


def ima(samples):
    pred, idx, out = 0, 0, []
    for x in samples:
        step, diff, code = STEP[idx], x - pred, 0
        if diff < 0:
            code, diff = 8, -diff
        dq = step >> 3
        if diff >= step: code |= 4; diff -= step; dq += step
        if diff >= step >> 1: code |= 2; diff -= step >> 1; dq += step >> 1
        if diff >= step >> 2: code |= 1; dq += step >> 2
        pred = max(-32768, min(32767, pred - dq if code & 8 else pred + dq))
        idx = max(0, min(88, idx + IDX[code & 7]))
        out.append(code)
    if len(out) & 1:
        out.append(0)
    return bytes(out[i] | out[i + 1] << 4 for i in range(0, len(out), 2)), len(samples)


def build(voice='Luciana', rate=215):
    keys = sorted(WORDS, key=lambda k: k.encode())
    head = 16 + 20 * len(keys)
    data, ents = bytearray(), []
    for k in keys:
        b, n = ima(speech(WORDS[k], voice, rate))
        ents.append((k, BASE + head + len(data), n))
        data += b
    img = bytearray(b'UVV1' + struct.pack('<III', len(keys), RATE, 0))
    for k, a, n in ents:
        img += k.encode().ljust(12, b'\0') + struct.pack('<II', a, n)
    img += data
    if BASE + len(img) > TOP:
        raise SystemExit(f'voice too big: {len(img)} bytes, room for {TOP - BASE}')
    return bytes(img), len(keys), sum(n for _, _, n in ents) / RATE


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'voz-ptbr.bin')
    img, n, sec = build(*(sys.argv[2:3] or []))
    open(out, 'wb').write(img)
    print(f'{out}: {n} words, {sec:.1f} s of speech, {len(img)} bytes ({100 * len(img) / (TOP - BASE):.0f}% of the room)')
