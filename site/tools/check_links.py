#!/usr/bin/env python3
"""Confere os links do site gerado, numa pasta local ou já publicado.

    python3 site/tools/check_links.py site/_site                     # pasta
    python3 site/tools/check_links.py https://dono.github.io/repo/   # publicado
    ... --externos   também confere links para fora (HEAD, depois GET)

Sai com 1 se algum link interno quebrar. Só biblioteca padrão.
"""
import argparse
import os
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d:
            self.ids.add(d['id'])
        for k in ('href', 'src', 'poster', 'data-manifesto'):
            v = d.get(k)
            if v and not v.startswith(('mailto:', 'javascript:', 'data:', 'tel:')):
                self.links.append(v)


def pega(url, metodo='GET'):
    req = urllib.request.Request(url, method=metodo, headers={'User-Agent': 'Mozilla/5.0 (link-check)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read() if metodo == 'GET' else b''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raiz')
    ap.add_argument('--externos', action='store_true')
    ap.add_argument('--ignora', action='append', default=[], help='prefixo de caminho interno a não conferir')
    a = ap.parse_args()
    web = a.raiz.startswith('http')
    base = a.raiz if not web else a.raiz.rstrip('/') + '/'
    fila, vistos, ruins, externos = ['index.html'], set(), [], set()
    ids = {}
    ancoras = []
    while fila:
        rel = fila.pop()
        if rel in vistos:
            continue
        vistos.add(rel)
        try:
            if web:
                st, corpo = pega(urllib.parse.urljoin(base, rel))
            else:
                caminho = os.path.join(base, rel)
                if os.path.isdir(caminho):
                    caminho = os.path.join(caminho, 'index.html')
                corpo = open(caminho, 'rb').read()
        except Exception as e:
            ruins.append((rel, str(e)))
            continue
        if not rel.endswith('.html'):
            continue
        p = Links()
        p.feed(corpo.decode('utf-8', 'replace'))
        ids[rel] = p.ids
        for l in p.links:
            u = urllib.parse.urlsplit(l)
            if u.scheme in ('http', 'https'):
                if not (web and l.startswith(base)):
                    externos.add(l)
                    continue
                u = urllib.parse.urlsplit('/' + l[len(base):])   # do próprio site: caminho a partir da raiz
            alvo = urllib.parse.urljoin('/' + rel, u.path)[1:] if u.path else rel
            alvo = urllib.parse.unquote(alvo)
            if any(alvo.startswith(i) for i in a.ignora):
                continue
            if alvo.endswith('/') or alvo == '':
                alvo += 'index.html'
            if u.fragment and alvo.endswith('.html'):
                ancoras.append((rel, alvo, u.fragment))
            fila.append(alvo)
    for de, alvo, frag in ancoras:
        if alvo in ids and frag not in ids[alvo]:
            ruins.append((f'{alvo}#{frag}', f'âncora não existe (link em {de})'))
    for r, e in ruins:
        print('QUEBRADO', r, e)
    print(f'{len(vistos)} caminhos internos, {len(ruins)} quebrados, {len(externos)} externos')
    if a.externos:
        for l in sorted(externos):
            try:
                try:
                    st, _ = pega(l, 'HEAD')
                except Exception:
                    st, _ = pega(l)
                print(st, l)
            except Exception as e:
                print('ERRO', l, e)
    sys.exit(1 if ruins else 0)


if __name__ == '__main__':
    main()
