// node --test site/tests/wx-proto.test.mjs: o wx-proto.js tem de dar os mesmos bytes que o tools/wx.py (fixtures.json).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import * as wx from '../static/js/wx-proto.js';

const fx = JSON.parse(readFileSync(new URL('./fixtures.json', import.meta.url)));
const fromHex = h => Uint8Array.from(h.match(/../g) || [], x => parseInt(x, 16));
const toHex = b => Buffer.from(b).toString('hex');
const sha = b => createHash('sha256').update(b).digest('hex');

function dados(n, semente) {           // o mesmo gerador do gen_fixtures.py
  let x = semente; const out = new Uint8Array(n);
  for (let i = 0; i < n; i++) { x = Number((BigInt(x) * 1103515245n + 12345n) & 0x7FFFFFFFn); out[i] = (x >> 16) & 255; }
  return out;
}

test('crc16 igual ao wx.py', () => {
  for (const c of fx.crc16) assert.equal(wx.crc16(fromHex(c.hex)), c.crc);
  assert.equal(wx.crc16(new TextEncoder().encode('123456789')), 0x31C3);   // CRC-16/XMODEM de referência
});

test('quadro do carregador (AA ... EF) igual ao wx.py', () => {
  for (const c of fx.pack_frame) assert.equal(toHex(wx.packFrame(c.cmd, c.arg, fromHex(c.data))), c.out);
});

test('embaralhamento KDHT/RBGI igual ao wx.py', () => {
  for (const c of fx.scramble) {
    const blk = dados(1024, c.seed);
    blk.set([0, 0xFF, 0x4B, 0x4B ^ 0xFF, 0x52, 0x52 ^ 0xFF, 0x44, 0x42], 0);
    assert.equal(sha(blk), c.in);
    assert.equal(sha(wx.scramble(blk, c.k, c.n)), c.out, `k=${c.k} n=${c.n}`);
  }
});

test('embaralhar duas vezes devolve o original', () => {
  const a = dados(1024, 42), b = a.slice();
  wx.scramble(wx.scramble(b, 4, 97), 4, 97);
  assert.deepEqual(b, a);
});

test('resposta do carregador: aceita a resposta, ignora o eco do cabo', () => {
  const resposta = wx.packFrame(0x42, 0x06, []);
  assert.deepEqual(wx.loaderAnswer(Array.from(resposta)), { cmd: 0x42, status: 0x06 });
  assert.equal(wx.loaderAnswer(Array.from(wx.packFrame(0x42, 0, []))), null);      // eco: status 00
  const ruim = Array.from(resposta); ruim[5] ^= 1;
  assert.equal(wx.loaderAnswer(ruim), null);                                        // CRC errado
});

test('blocos da imagem: 1024 bytes, o último completado com FF', () => {
  const img = dados(5 * 1024 + 10, 3);
  const bl = wx.imageBlocks(img);
  assert.equal(bl.length, 6);
  assert.ok(bl.every(b => b.length === 1024));
  assert.equal(bl[5][10], 0xFF);
  assert.deepEqual(bl[0], img.subarray(0, 1024));                                  // bloco 0 vai como está
});

test('quadro do link (5A A5 ...) igual ao wx.py', () => {
  for (const c of fx.link_frame) assert.equal(toHex(wx.linkFrame(c.cmd, c.addr, fromHex(c.data))), c.out);
});

test('Studio (0xDA bytes) igual ao wx.py', () => {
  for (const c of fx.studio) assert.equal(toHex(wx.studioImage(c.json)), c.out);
});

test('rgb565 igual ao wx.py', () => {
  for (const c of fx.rgb565) assert.equal(wx.rgb565(c.hex), c.v);
});

test('WXCF: apps escondidos e só recepção, nunca a faixa de fábrica', () => {
  const img = dados(4096, fx.patch_cfg.seed);
  const dv = new DataView(img.buffer);
  dv.setUint32(0, 0x20004000, true); dv.setUint32(4, 0x08001101, true);
  img.set([0x57, 0x58, 0x43, 0x46], 2000);
  assert.equal(sha(img), fx.patch_cfg.in_sha);
  const out = wx.patchCfg(img, { hide: fx.patch_cfg.hide, listenOnly: true });
  assert.equal(sha(out), fx.patch_cfg.out_sha);
  assert.equal(new DataView(out.buffer).getUint32(2008, true) & 2, 0);
  assert.equal(wx.checkImage(img), null);
  img.set([0x57, 0x58, 0x43, 0x46], 3000);
  assert.match(wx.checkImage(img), /WXCF/);                                           // duas vezes: recusa
});

test('checkImage recusa o que não é firmware do UV-32', () => {
  assert.ok(wx.checkImage(new Uint8Array(4)));
  assert.ok(wx.checkImage(new Uint8Array(121 * 1024)));
  const img = new Uint8Array(4096); new DataView(img.buffer).setUint32(0, 0x10000000, true);
  assert.ok(wx.checkImage(img));
});

test('imagem de abertura RGB565 igual ao wx.py', { skip: !fx.picture_sha }, () => {
  const rgba = new Uint8Array(240 * 320 * 4);
  for (let y = 0; y < 320; y++) for (let x = 0; x < 240; x++) {
    const o = (y * 240 + x) * 4;
    rgba[o] = Math.floor(x * 255 / 239); rgba[o + 1] = Math.floor(y * 255 / 319); rgba[o + 2] = ((x + y) * 7) & 255; rgba[o + 3] = 255;
  }
  assert.equal(sha(wx.pictureBytes(rgba)), fx.picture_sha);
});

test('cleanText: só o que o rádio mostra', () => {
  assert.equal(wx.cleanText('py2abc-ção!', 11), 'PY2ABC-CAO');
  assert.equal(wx.cleanText('x'.repeat(30), 11).length, 11);
});

test('checkBackup', () => {
  assert.ok(wx.checkBackup(new Uint8Array(10)));
  assert.match(wx.checkBackup(new Uint8Array(wx.FLASH_SIZE).fill(0xFF)), /vazio/);
  const b = new Uint8Array(wx.FLASH_SIZE); assert.equal(wx.checkBackup(b), null);
});

test('pacote de idiomas: as regras do wx.py lang', () => {
  const ok = new Uint8Array(64); ok.set([0x57, 0x58, 0x4C, 0x47, 3, 0, 1]);
  assert.equal(wx.checkLang(ok), '');
  assert.equal(wx.LANG_BASE, 0x1F9000);
  const fmt = ok.slice(); fmt[6] = 2; assert.match(wx.checkLang(fmt), /WXLG/);
  const nome = ok.slice(); nome[0] = 0x55; assert.match(wx.checkLang(nome), /WXLG/);
  const grande = new Uint8Array(0x7001); grande.set(ok.subarray(0, 8)); assert.match(wx.checkLang(grande), /0x7000/);
  assert.match(wx.checkLang(new Uint8Array(0)), /vazio/);
});
