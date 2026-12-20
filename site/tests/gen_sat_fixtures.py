#!/usr/bin/env python3
"""Gera as imagens SAXB de referência com o próprio `tools/wx.py sat --dry`, para o teste do sat-core.js
(node --test site/tests/sat.test.mjs). O teste em JavaScript calcula as mesmas passagens e compara byte a byte.

    python3 site/tests/gen_sat_fixtures.py           # reescreve site/tests/sat/
    python3 site/tests/gen_sat_fixtures.py --check   # só confere que as imagens estão em dia

Precisa do pacote sgp4 e do pyserial (o wx.py importa os dois). Os TLEs ficam congelados em sat/tles.txt, e as
posições dos casos são lugares públicos (nada de estação de ninguém).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
DIR = AQUI / 'sat'
CAT = json.load(open(RAIZ / 'site' / 'static' / 'dados' / 'satelites.json', encoding='utf-8'))['satelites']

T0 = 1797724800.0 + 1234.567          # 2026-12-20 00:20:34 UTC, perto da época dos TLEs congelados
PADRAO = [s for s in CAT if s['pre']]


def sat(s):
    d = {k: s[k] for k in ('name', 'norad', 'down', 'up', 'tone')}
    if s.get('mode'):
        d['mode'] = s['mode']
    return d


CASOS = [
    # os oito do exemplo, localizador de 4 letras (ARRL, Newington), padrões do wx.py
    dict(nome='padrao-fn31', cfg=dict(locator='FN31', satellites=[sat(s) for s in PADRAO]), t0=T0, days=10, min_el=5),
    # localizador de 6 letras, altitude, 3 dias
    dict(nome='loc6-gh64', cfg=dict(locator='GH64hd', alt_m=1100, satellites=[sat(s) for s in PADRAO[:5]]), t0=T0 + 7777.25,
         days=3, min_el=10),
    # lat/lon, todos os satélites (o wx.py corta em 16), elevação mínima 0: passa do limite de 890 passagens
    dict(nome='todos-latlon', cfg=dict(lat=-15.7939, lon=-47.8828, alt_m=1172, satellites=[sat(s) for s in CAT]), t0=T0,
         days=16, min_el=0),
    # hemisfério norte, oeste de Greenwich negativo e leste positivo, modos de recepção
    dict(nome='leste-modos', cfg=dict(lat=52.3676, lon=4.9041, satellites=[sat(s) for s in CAT[15:24]]), t0=T0 - 86400.5,
         days=2, min_el=3),
]


def gera(dest):
    dest.mkdir(parents=True, exist_ok=True)
    tles = DIR / 'tles.txt'
    for c in CASOS:
        cfg = dict(c['cfg'], tle_files=[str(tles)])
        p = dest / (c['nome'] + '.json')
        p.write_text(json.dumps(cfg, indent=1))
        out = dest / (c['nome'] + '.bin')
        r = subprocess.run([sys.executable, str(RAIZ / 'tools' / 'wx.py'), 'sat', str(p), '--dry', str(out),
                            '--t0', repr(c['t0']), '--days', str(c['days']), '--min-el', str(c['min_el'])],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr)
        print(c['nome'] + ': ' + r.stdout.splitlines()[0])
        p.unlink()


def main():
    if not (DIR / 'tles.txt').exists():
        DIR.mkdir(parents=True, exist_ok=True)
        tle = json.load(open(RAIZ / 'site' / 'static' / 'dados' / 'tle.json', encoding='utf-8'))['tle']
        (DIR / 'tles.txt').write_text(tle)
    casos = [dict(nome=c['nome'], cfg=c['cfg'], t0=c['t0'], days=c['days'], min_el=c['min_el']) for c in CASOS]
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            gera(Path(tmp))
            ruins = [c['nome'] for c in CASOS
                     if (Path(tmp) / (c['nome'] + '.bin')).read_bytes() != (DIR / (c['nome'] + '.bin')).read_bytes()]
        if ruins or json.loads((DIR / 'casos.json').read_text()) != casos:
            sys.exit('imagens de satélite desatualizadas: ' + ', '.join(ruins or ['casos.json']))
        print('imagens de satélite em dia')
        return
    gera(DIR)
    (DIR / 'casos.json').write_text(json.dumps(casos, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
