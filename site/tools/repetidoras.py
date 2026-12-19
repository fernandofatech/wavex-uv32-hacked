#!/usr/bin/env python3
"""Lista de repetidoras de radioamador do Brasil, a partir dos dados abertos da Anatel.

    python3 site/tools/repetidoras.py ENTRADA.csv [--data 19/12/2026]

ENTRADA é o Estacoes_Radioamador.csv de dentro de
https://www.anatel.gov.br/dadosabertos/paineis_de_dados/outorga_e_licenciamento/estacoes_licenciadas.zip
(separado por ";", UTF-8), ou uma cópia já reduzida com as colunas indicativo, titular, freq_1_mhz, freq_2_mhz,
municipio, uf, status. Fonte: Anatel, Dados Abertos, "Estações Licenciadas".

Saem em site/static/dados/ (copiado para /dados/ no site):
  repetidoras-br.json   para a página (filtro por estado e faixa)
  repetidoras-br.csv    no formato CSV do CHIRP, para o editor de canais ou o CHIRP

Sem dados pessoais: nome e CPF nunca saem; o indicativo só sai quando a repetidora é de uma entidade (CNPJ:
clube, LABRE, prefeitura), nunca de pessoa física. Só 2 m e 70 cm, licença não vencida. A Anatel não publica
tom CTCSS: a coluna fica vazia e o rádio acha o tom pela busca de tom.
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'static', 'dados')
CHIRP = ['Location', 'Name', 'Frequency', 'Duplex', 'Offset', 'Tone', 'rToneFreq', 'cToneFreq', 'DtcsCode',
         'DtcsPolarity', 'Mode', 'TStep', 'Skip', 'Comment', 'URCALL', 'RPT1CALL', 'RPT2CALL']


def mhz(t):
    t = (t or '').strip().replace(',', '.')
    try:
        return round(float(t), 4)
    except ValueError:
        return None


def pares(texto):
    """"147,360 / 147,960 MHz" -> (147.36, 147.96)."""
    nums = [mhz(n) for n in re.findall(r'\d{2,3}[.,]\d+', texto or '')]
    nums = [n for n in nums if n]
    return (nums[0], nums[1]) if len(nums) >= 2 else (nums[0], None) if nums else (None, None)


def faixa(f):
    return '2m' if 144 <= f <= 148 else '70cm' if 430 <= f <= 440 else ''


def saida_entrada(a, b):
    """A ordem do par varia na Anatel. Saída: em 2 m, a mais perto de 146,6-147,4 MHz; em 70 cm, a mais alta."""
    if b is None:
        return a, None
    if faixa(a) == '2m':
        dist = lambda f: 0 if 146.6 <= f <= 147.4 else min(abs(f - 146.6), abs(f - 147.4))
        return (a, b) if dist(a) <= dist(b) else (b, a)
    return (a, b) if a >= b else (b, a)


def linhas(caminho):
    with open(caminho, encoding='utf-8-sig', newline='') as f:
        amostra = f.read(4096)
        f.seek(0)
        sep = ';' if amostra.count(';') > amostra.count(',') else ','
        for r in csv.DictReader(f, delimiter=sep):
            k = {re.sub(r'\W+', '_', (n or '').strip().lower()): (v or '').strip() for n, v in r.items()}
            if 'freq_1_mhz' in k:                      # cópia reduzida
                a, b = mhz(k['freq_1_mhz']), mhz(k['freq_2_mhz'])
                pj = k.get('titular') == 'pessoa_juridica'
                yield dict(ind=k.get('indicativo', ''), pj=pj, a=a, b=b, mun=k.get('municipio', ''), uf=k.get('uf', ''),
                           st=k.get('status', ''))
                continue
            tipo = next((v for n, v in k.items() if n.startswith('tipo_de_esta')), '')
            if 'repetidora' not in tipo.lower():
                continue
            freq = next((v for n, v in k.items() if n.startswith('frequ')), '')
            a, b = pares(freq)
            ident = next((v for n, v in k.items() if 'tipo' in n and ('cpf' in n or 'cnpj' in n or 'identif' in n)), '')
            yield dict(ind=k.get('indicativo', ''), pj='cnpj' in ident.lower() or 'jur' in ident.lower(), a=a, b=b,
                       mun=next((v for n, v in k.items() if n.startswith('munic')), ''),
                       uf=next((v for n, v in k.items() if n.startswith('uf_da_esta')), k.get('uf', '')),
                       st=next((v for n, v in k.items() if n.startswith('situa') or n.startswith('status')), ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entrada')
    ap.add_argument('--data', default='', help='data de atualização dos dados da Anatel (vai para a página)')
    a = ap.parse_args()
    lista, vistos = [], set()
    for r in linhas(a.entrada):
        if not r['a'] or 'venc' in r['st'].lower():
            continue
        out, inp = saida_entrada(r['a'], r['b'])
        fx = faixa(out)
        if not fx or (inp and faixa(inp) != fx):
            continue
        chave = (out, inp, r['mun'], r['uf'])
        if chave in vistos:
            continue
        vistos.add(chave)
        lista.append(dict(s=out, e=inp, f=fx, m=r['mun'].title() if r['mun'].isupper() else r['mun'], uf=r['uf'].upper(),
                          i=r['ind'].upper() if r['pj'] else ''))
    lista.sort(key=lambda x: (x['uf'], x['m'], x['s']))
    os.makedirs(OUT, exist_ok=True)
    json.dump({'fonte': 'Anatel, Dados Abertos: Estações Licenciadas (Serviço de Radioamador, estações repetidoras)',
               'url': 'https://www.anatel.gov.br/dadosabertos/paineis_de_dados/outorga_e_licenciamento/estacoes_licenciadas.zip',
               'data': a.data, 'repetidoras': lista},
              open(os.path.join(OUT, 'repetidoras-br.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(OUT, 'repetidoras-br.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\r\n')
        w.writerow(CHIRP)
        for n, r in enumerate(lista, 1):
            off = round(abs(r['e'] - r['s']), 4) if r['e'] else 0
            dup = '' if not r['e'] or off == 0 else '+' if r['e'] > r['s'] else '-'
            nome = (r['i'] or ('RPT ' + r['m'])).upper()
            nome = re.sub(r'[^A-Z0-9 ./-]', '', nome.encode('ascii', 'ignore').decode())[:12].strip()
            w.writerow([n, nome, '%.6f' % r['s'], dup, '%.6f' % off, '', '88.5', '88.5', '023', 'NN', 'FM', '5.00', '',
                        '%s/%s' % (r['m'], r['uf']), '', '', ''])
    print('%d repetidoras (2 m %d, 70 cm %d) em %s' % (len(lista), sum(r['f'] == '2m' for r in lista),
                                                     sum(r['f'] == '70cm' for r in lista), os.path.relpath(OUT)))


if __name__ == '__main__':
    sys.exit(main())
