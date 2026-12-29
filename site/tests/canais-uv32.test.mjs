// node --test site/tests/*.test.mjs: o editor de canais do UV-32 tem de montar a área de canais igual ao
// tools/wx.py channels (canais-fixtures.json, de gen_canais.py), e o núcleo (canais-core.js) tem de ler o CSV do CHIRP
// e travar a transmissão fora de 144-148 e 430-440 MHz.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as core from '../static/js/canais-core.js';
import * as uv from '../static/js/canais-uv32.js';

const fx = JSON.parse(readFileSync(new URL('./canais-fixtures.json', import.meta.url)));
const hex = b => Buffer.from(b).toString('hex');

test('CSV do CHIRP -> área de canais igual à do wx.py', () => {
  const rows = core.chirpToRows(fx.csv);
  assert.equal(rows.length, 7);
  assert.equal(hex(uv.image(rows)), fx.chx);
});

test('área de canais -> linhas -> mesma área (nada muda sem edição)', () => {
  const b = Uint8Array.from(Buffer.from(fx.chx, 'hex'));
  const recs = uv.decodeChx(b);
  assert.equal(recs.length, 7);
  const rows = recs.map((c, i) => uv.toRow(c, i));
  assert.deepEqual(rows.map(r => r.tone), ['', 'Tone', 'TSQL', 'DTCS', '', '', '']);
  assert.equal(rows[1].duplex, '+');
  assert.equal(rows[1].offset, 60000);
  assert.equal(rows[2].ctone, 123);
  assert.equal(rows[3].dtcs, '754');
  assert.equal(rows[4].duplex, 'off');
  assert.equal(rows[6].skip, true);
  assert.equal(hex(uv.image(rows)), fx.chx);
  const viaCsv = core.chirpToRows(core.rowsToChirp(rows)).map((r, i) => ({ ...r, zone: rows[i].zone }));
  assert.equal(hex(uv.image(viaCsv)), fx.chx);
});

test('backup de 2 MB: lê a lista e as zonas; sem lista, nenhuma linha', () => {
  const bin = new Uint8Array(0x200000).fill(0xFF);
  assert.equal(uv.open(bin).rows.length, 0);
  bin.set(Buffer.from(fx.chx, 'hex'), uv.CHX);
  const z = new Uint8Array(4 + 15 * 12); z.set([0x57, 0x58, 0x5A, 0x4E]); z.set(Buffer.from('CLUBE'), 4);
  bin.set(z, uv.ZON);
  const { rows, zonas } = uv.open(bin);
  assert.equal(rows.length, 7);
  assert.equal(zonas[0], 'CLUBE');
  assert.equal(rows[0].zoneName, 'CLUBE');
  assert.throws(() => uv.open(new Uint8Array(10)), /not-bin/);
});

test('transmissão só nas faixas: um canal de 462 MHz vira só recepção (NOTX)', () => {
  const rows = [core.emptyRow({ freq: 46256250, name: 'GMRS' }), core.emptyRow({ freq: 14652000, name: 'OK' })];
  assert.equal(core.enforceTx(rows), 1);
  const recs = uv.decodeChx(uv.image(rows));
  assert.equal(recs[0].flags & 2, 2);
  assert.equal(recs[1].flags & 2, 0);
});
