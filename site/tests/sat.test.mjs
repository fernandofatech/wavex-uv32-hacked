// node --test site/tests/sat.test.mjs: o sat-core.js tem de dar a mesma imagem SAXB que o `tools/wx.py sat --dry`
// (site/tests/sat/*.bin, gerados por gen_sat_fixtures.py com os mesmos TLEs, posição e t0).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as sat from '../static/js/sat-core.js';

const dir = new URL('./sat/', import.meta.url);
const casos = JSON.parse(readFileSync(new URL('casos.json', dir)));
const tles = sat.readTles(readFileSync(new URL('tles.txt', dir), 'utf8'));

function monta(c) {
  const sats = c.cfg.satellites.filter(s => tles.has(s.norad)).map(s => ({ ...s, tle: tles.get(s.norad) }));
  const [lat, lon] = c.cfg.locator ? sat.locator(c.cfg.locator) : [c.cfg.lat, c.cfg.lon];
  return sat.saxImage(sats, lat, lon, c.t0, c.days, c.min_el, c.cfg.alt_m || 0);
}

for (const c of casos) {
  test(`imagem SAXB igual à do wx.py: ${c.nome}`, () => {
    const esperado = new Uint8Array(readFileSync(new URL(c.nome + '.bin', dir)));
    const { img } = monta(c);
    assert.equal(img.length, esperado.length, 'tamanho (número de passagens)');
    const dif = [];
    for (let i = 0; i < img.length; i++) if (img[i] !== esperado[i]) dif.push(i);
    assert.deepEqual(dif, [], `bytes diferentes: ${dif.slice(0, 10).join(', ')}`);
  });
}

test('o caso com todos os satélites passa do limite: 16 satélites e 890 passagens', () => {
  const r = sat.readSax(monta(casos.find(c => c.nome === 'todos-latlon')).img);
  assert.equal(r.sats, 16);
  assert.equal(r.passes, 890);
});

test('localizador igual ao do wx.py', () => {
  assert.deepEqual(sat.locator('FN31'), [41.5, -73]);
  const [la, lo] = sat.locator('GH64hd');
  assert.ok(Math.abs(la - -15.854166666666666) < 1e-12 && Math.abs(lo - -47.375) < 1e-12);
  assert.equal(sat.toLocator(-15.854, -47.375), 'GH64hd');
  assert.throws(() => sat.locator('ZZ99'));
});

test('round do Python: metade vai para o par', () => {
  assert.deepEqual([0.5, 1.5, 2.5, -0.5, -1.5, 2.4999, 2.5001].map(sat.pyRound), [0, 2, 2, 0, -2, 2, 3]);
});

test('número do tom igual ao do wx.py', () => {
  assert.equal(sat.toneNo(67), 1);
  assert.equal(sat.toneNo(141.3), 23);
  assert.equal(sat.toneNo(254.1), 50);
  assert.equal(sat.toneNo(60), 0);
  assert.equal(sat.toneNo('x'), 0);
});
