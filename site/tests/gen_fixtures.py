#!/usr/bin/env python3
"""Gera fixtures.json com as saídas do tools/wx.py, para o teste do wx-proto.js (node --test site/tests/wx-proto.test.mjs).

    python3 site/tests/gen_fixtures.py          # reescreve fixtures.json
    python3 site/tests/gen_fixtures.py --check  # só confere que o arquivo está em dia

Não precisa de pyserial (um módulo falso ocupa o lugar). A imagem de teste do `picture` precisa do Pillow.
"""
import hashlib
import importlib.util
import json
import struct
import sys
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.modules.setdefault('serial', types.ModuleType('serial'))
spec = importlib.util.spec_from_file_location('wx', RAIZ / 'tools' / 'wx.py')
wx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wx)


def dados(n, semente):
    """Bytes de teste previsíveis, iguais aos do teste em JavaScript."""
    x, out = semente, bytearray()
    for _ in range(n):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        out.append(x >> 16 & 255)
    return bytes(out)


def gradiente():
    from PIL import Image
    im = Image.new('RGB', (240, 320))
    im.putdata([((x * 255) // 239, (y * 255) // 319, ((x + y) * 7) & 255) for y in range(320) for x in range(240)])
    return im


def main():
    fx = {}
    fx['crc16'] = [{'hex': d.hex(), 'crc': wx.crc16(d)} for d in (b'', b'123456789', dados(300, 7), dados(1024, 9))]
    fx['pack_frame'] = [{'cmd': c, 'arg': a, 'data': d.hex(), 'out': wx.pack_frame(c, a, d).hex()}
                        for c, a, d in ((0x42, 0, b''), (0x01, 0, b'BOOTLOADER'), (0x04, 0, bytes([97])), (0x03, 5, dados(1024, 3)))]
    sc = []
    for n in (1, 5, 6, 97):
        for k in sorted({0, 1, 2, 3, 4, 5, n - 2, n - 1} & set(range(n))):
            blk = bytearray(dados(1024, 100 + k))
            blk[0:8] = bytes([0, 0xFF, 0x4B, 0x4B ^ 0xFF, 0x52, 0x52 ^ 0xFF, 0x44, 0x42])
            sc.append({'k': k, 'n': n, 'in': hashlib.sha256(bytes(blk)).hexdigest(), 'seed': 100 + k,
                       'out': hashlib.sha256(bytes(wx.scramble(blk, k, n))).hexdigest()})
    fx['scramble'] = sc
    fx['link_frame'] = [{'cmd': c, 'addr': a, 'data': d.hex(), 'out': wx.Link._build(c, a, d).hex()}
                        for c, a, d in (('H', 0, b''), ('V', 0, b''), ('R', 0x1A6000, bytes([1, 0])), ('E', 0x180000, b''),
                                        ('W', 0x1A6010, dados(200, 5)), ('T', 0, bytes([5])), ('Q', 0, b''))]
    studio = json.load(open(RAIZ / 'hacked' / 'studio.json'))
    fx['studio'] = []
    for call, line2 in (('', None), ('PY2ABC', None), ('PY2ABC', 'TESTE 123')):
        s = dict(studio, call=call)
        if line2 is not None:
            s['line2'] = line2
        fx['studio'].append({'json': s, 'out': wx.studio_image(s).hex()})
    fx['studio'].append({'json': {'call': 'X'}, 'out': wx.studio_image({'call': 'X'}).hex()})
    fx['rgb565'] = [{'hex': h, 'v': wx.rgb565(h)} for h in ('#000000', '#FFFFFF', '#2DD4BF', '#0B0E13', '#F87171')]
    cfg = bytearray(dados(4096, 11))
    cfg[0:8] = struct.pack('<II', 0x20004000, 0x08001101)
    cfg[2000:2004] = b'WXCF'
    fx['patch_cfg'] = {'seed': 11, 'in_sha': hashlib.sha256(bytes(cfg)).hexdigest(),
                       'out_sha': hashlib.sha256(bytes(wx.patch_cfg(bytearray(cfg), 0b1010, 1))).hexdigest(), 'hide': 0b1010}
    try:
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.png') as t:
            gradiente().save(t.name)
            fx['picture_sha'] = hashlib.sha256(wx.picture_bytes(t.name)).hexdigest()
    except ImportError:
        pass
    texto = json.dumps(fx, indent=1, sort_keys=True) + '\n'
    alvo = Path(__file__).with_name('fixtures.json')
    if '--check' in sys.argv:
        if alvo.read_text() != texto:
            sys.exit('fixtures.json desatualizado: rode python3 site/tests/gen_fixtures.py')
        print('fixtures.json em dia')
        return
    alvo.write_text(texto)
    print('fixtures.json gravado')


if __name__ == '__main__':
    main()
