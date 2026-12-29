#!/usr/bin/env python3
"""Gera canais-fixtures.json: a área de canais que tools/wx.py channels montaria para um CSV de teste, para o teste
do editor de canais (node --test site/tests/canais-uv32.test.mjs) comparar byte a byte.

    python3 site/tests/gen_canais.py
"""
import csv
import importlib.util
import io
import json
import sys
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.modules.setdefault('serial', types.ModuleType('serial'))       # wx.py importa pyserial; aqui não fala com nada
spec = importlib.util.spec_from_file_location('wx', RAIZ / 'tools' / 'wx.py')
wx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wx)

CSV = '''Location,Name,Frequency,Duplex,Offset,Tone,rToneFreq,cToneFreq,DtcsCode,DtcsPolarity,Mode,TStep,Skip,Power,Zone
1,SIMPLEX 2M,146.520000,,0.000000,,88.5,88.5,023,NN,FM,5.00,,High,1
2,RPT A,147.000000,+,0.600000,Tone,100.0,88.5,023,NN,NFM,12.50,,Low,2
3,RPT70,439.500000,-,5.000000,TSQL,88.5,123.0,023,NN,FM,12.50,S,Mid,0
4,DCS,145.300000,,0,DTCS,88.5,88.5,754,NN,FM,5,,,0
5,AIR,121.500000,off,0,,88.5,88.5,023,NN,AM,25,,,3
6,AIR FM,119.100000,,0,,88.5,88.5,023,NN,FM,25,,,0
7,NOME LONGO DEMAIS,433.500000,,0,,88.5,88.5,023,NN,USB,5,S,low,0
'''


def main():
    rows = list(csv.DictReader(io.StringIO(CSV)))
    chans = []
    for r in rows:
        c = wx.chan_from_row(r, len(chans) + 1)
        if c:
            chans.append(c)
    json.dump({'csv': CSV, 'chx': wx.chx_image(chans).hex()},
              open(Path(__file__).with_name('canais-fixtures.json'), 'w'), indent=1)
    print('%d canais' % len(chans))


if __name__ == '__main__':
    main()
