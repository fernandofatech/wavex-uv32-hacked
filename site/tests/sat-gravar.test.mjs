// node --test site/tests/sat-gravar.test.mjs: grava a imagem de satélites num rádio de mentira (o link do WaveX 8.5
// por cima de um chip de 2 MB em memória) com o mesmo WaveX do site e confere que só a área de satélites mudou.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { WaveX } from '../static/js/wx-serial.js';
import { crc16 } from '../static/js/wx-proto.js';
import { SAX, SAX_AREA, readSax } from '../static/js/sat-core.js';

function radioFalso() {
  const chip = new Uint8Array(0x200000).fill(0x5A);       // tudo "ocupado", para ver qualquer apagão fora da área
  const log = [];
  let ctl, buf = [];
  const responde = b => ctl.enqueue(Uint8Array.from(b));
  function quadro() {
    for (;;) {
      const i = buf.findIndex((b, k) => b === 0x5A && buf[k + 1] === 0xA5);
      if (i < 0) { buf = buf.slice(-1); return; }
      buf = buf.slice(i);
      if (buf.length < 8) return;
      const n = (buf[6] << 8) | buf[7];
      if (buf.length < 10 + n) return;
      const body = Uint8Array.from(buf.slice(2, 8 + n)), c = (buf[8 + n] << 8) | buf[9 + n];
      buf = buf.slice(10 + n);
      if (crc16(body) !== c) { responde([0x15, 0x43]); continue; }
      const cmd = String.fromCharCode(body[0]), addr = (body[1] << 16) | (body[2] << 8) | body[3], data = body.subarray(6);
      log.push([cmd, addr, data.length]);
      if (cmd === 'H') responde([6, 0xEF, 0x40, 0x15, 0]);
      else if (cmd === 'V') responde([6, 9, 2, 3, 0xE8, 3, 0, 0]);
      else if (cmd === 'Q') responde([6]);
      else if (cmd === 'R') { const k = (data[0] << 8) | data[1], d = chip.subarray(addr, addr + k), cc = crc16(d); responde([6, ...d, cc >> 8, cc & 255]); }
      else if (cmd === 'E') { if (addr < 0x180000) { responde([0x15, 0x41]); continue; } chip.fill(0xFF, addr, addr + 4096); responde([6]); }
      else if (cmd === 'W') { if (addr < 0x180000) { responde([0x15, 0x41]); continue; } chip.set(data, addr); responde([6]); }
      else responde([0x15, 0x46]);
    }
  }
  const port = {
    async open() {}, async setSignals() {}, async close() {},
    readable: new ReadableStream({ start(c) { ctl = c; } }),
    writable: new WritableStream({ write(ch) { for (const b of ch) if (!(buf.length === 0 && b === 0xFF)) buf.push(b); quadro(); } }),
  };
  return { port, chip, log };
}

test('grava a imagem de satélites só na área 0x1A8000, lê de volta e confere', async () => {
  const img = new Uint8Array(readFileSync(new URL('./sat/padrao-fn31.bin', import.meta.url)));
  assert.ok(readSax(img));
  const r = radioFalso();
  const antes = r.chip.slice();
  const wx = await new WaveX(r.port).open();
  await wx.writeBlock(SAX, img, null, SAX_AREA);
  const back = await wx.read(SAX, img.length);
  await wx.close();
  assert.deepEqual(back, img);
  for (const [cmd, addr, n] of r.log) if (cmd === 'E' || cmd === 'W') assert.ok(addr >= SAX && addr + n <= SAX + SAX_AREA, `${cmd} fora da área em ${addr.toString(16)}`);
  assert.equal(r.log.filter(([c]) => c === 'E').length, 8, 'apaga os 8 setores, como o wx.py (whole=0x8000)');
  const wr = r.log.filter(([c]) => c === 'W');
  assert.deepEqual(wr.at(-1), ['W', SAX, 16], 'o cabeçalho vai por último');
  for (let i = 0; i < antes.length; i += 4096) {
    if (i >= SAX && i < SAX + SAX_AREA) continue;
    assert.deepEqual(r.chip.subarray(i, i + 4096), antes.subarray(i, i + 4096), `setor ${i.toString(16)} mudou`);
  }
  assert.ok(r.chip.subarray(SAX + img.length, SAX + SAX_AREA).every(b => b === 0xFF), 'o resto da área fica apagado');
});
