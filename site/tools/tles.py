#!/usr/bin/env python3
"""Baixa os TLEs dos satélites da página satelites.html para um arquivo do próprio site (dados/tle.json).

É a reserva da página: ela tenta o CelesTrak direto do navegador e, se não der, usa este arquivo. O Pages roda
este script a cada publicação, e o workflow tle.yml pede uma publicação por dia.

    python3 site/tools/tles.py                                  # escreve site/static/dados/tle.json
    python3 site/tools/tles.py --out build/pages/dados/tle.json

Baixa o grupo "amateur" do CelesTrak e, um por um, os satélites do catálogo (dados/satelites.json) que não estão
no grupo. Só biblioteca padrão.
"""
import argparse
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
GRUPO = 'https://celestrak.org/NORAD/elements/gp.php?GROUP=amateur&FORMAT=tle'
UM = 'https://celestrak.org/NORAD/elements/gp.php?CATNR=%d&FORMAT=tle'


def baixa(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'uv32-hacked-site (tles.py)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def trios(texto):
    """[(nome, linha1, linha2)] de um texto de TLE, conferindo o formato."""
    ls = [ln.rstrip() for ln in texto.splitlines() if ln.strip()]
    out = []
    for i in range(len(ls) - 2):
        if ls[i + 1].startswith('1 ') and ls[i + 2].startswith('2 ') and len(ls[i + 1]) >= 69 and len(ls[i + 2]) >= 69:
            out.append((ls[i].strip(), ls[i + 1], ls[i + 2]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(SITE / 'static' / 'dados' / 'tle.json'))
    a = ap.parse_args()
    cat = json.load(open(SITE / 'static' / 'dados' / 'satelites.json', encoding='utf-8'))['satelites']
    sats = trios(baixa(GRUPO))
    if len(sats) < 20:
        sys.exit('o CelesTrak devolveu %d satélites; fica o arquivo anterior' % len(sats))
    tem = {int(l2[2:7]) for _, _, l2 in sats}
    faltam = sorted({s['norad'] for s in cat} - tem)
    for n in faltam:
        time.sleep(1)
        try:
            extra = trios(baixa(UM % n))
        except Exception as e:  # noqa: BLE001
            print('  sem TLE para %d: %s' % (n, e))
            continue
        sats += extra[:1]
        if not extra:
            print('  sem TLE para %d' % n)
    texto = ''.join('%s\n%s\n%s\n' % t for t in sats)
    dados = {
        'atualizado': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'fonte': 'CelesTrak (celestrak.org), grupo amateur e satélites avulsos',
        'satelites': len(sats),
        'tle': texto,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(dados, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
    print('%d satélites em %s (%d avulsos)' % (len(sats), a.out, len(faltam)))


if __name__ == '__main__':
    main()
