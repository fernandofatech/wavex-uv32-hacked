#!/usr/bin/env python3
"""Copia os .bin das releases publicadas para o site e escreve firmware/index.json.

Uso (no workflow de Pages):
    python3 site/tools/firmware_index.py --repo dono/repo --out build/pages/firmware

Só entram arquivos que batem com --match (padrão: .bin). Nunca entra um .ufw nem nada com
"stock" no nome. O pacote de voz (voz-ptbr.bin, GPL-3.0) entra como kind "voz"; o de idiomas (idiomas-hx.lng) como "lang". Sem releases, escreve um índice vazio e sai com 0.
Só usa a biblioteca padrão do Python. O token vem de GH_TOKEN (opcional, evita limite da API).
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

PROIBIDO = re.compile(r'(\.ufw$|stock)', re.I)


def pega(url, token, accept='application/vnd.github+json'):
    req = urllib.request.Request(url, headers={'Accept': accept, 'User-Agent': 'site-firmware-index'})
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def tipo(nome):
    n = nome.lower()
    if n.endswith('.json'):
        return 'studio'
    if n.endswith('.png'):
        return 'picture'
    if n.endswith('.lng'):
        return 'lang'
    if 'voz' in n or 'voice' in n:
        return 'voz'
    if 'nrfb' in n:
        return 'nrfb'
    if 'nrf' in n:
        return 'nrf'
    return 'bin'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--match', default=r'\.bin$')
    ap.add_argument('--max', type=int, default=6, help='quantas releases guardar')
    a = ap.parse_args()
    token = os.environ.get('GH_TOKEN', '')
    os.makedirs(a.out, exist_ok=True)
    idx = {'releases': []}
    try:
        rels = json.loads(pega(f'https://api.github.com/repos/{a.repo}/releases?per_page=30', token))
    except Exception as e:  # sem rede ou sem releases: o site sai sem arquivos
        print('aviso: não deu para listar as releases:', e, file=sys.stderr)
        rels = []
    pat = re.compile(a.match, re.I)
    for rel in rels:
        if rel.get('draft') or len(idx['releases']) >= a.max:
            continue
        tag = rel['tag_name']
        if '/' in tag or '..' in tag:
            continue
        files = []
        for asset in rel.get('assets', []):
            nome = asset['name']
            if not pat.search(nome) or PROIBIDO.search(nome) or '/' in nome:
                continue
            dados = pega(asset['url'], token, 'application/octet-stream')
            os.makedirs(os.path.join(a.out, tag), exist_ok=True)
            with open(os.path.join(a.out, tag, nome), 'wb') as f:
                f.write(dados)
            files.append({'name': nome, 'kind': tipo(nome), 'size': len(dados),
                          'sha256': hashlib.sha256(dados).hexdigest()})
            print(f'{tag}/{nome} {len(dados)} bytes')
        if files:
            idx['releases'].append({'tag': tag, 'name': rel.get('name') or tag,
                                    'prerelease': bool(rel.get('prerelease')),
                                    'published': rel.get('published_at'),
                                    'url': rel.get('html_url'), 'files': files})
    with open(os.path.join(a.out, 'index.json'), 'w') as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)
    print(len(idx['releases']), 'release(s) no índice')


if __name__ == '__main__':
    main()
