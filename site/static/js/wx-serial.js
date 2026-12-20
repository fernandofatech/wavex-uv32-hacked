// wx-serial.js: talks to the UV-32 over Web Serial (Chrome or Edge on a computer).
//
// The Link class (the serial reader with timeouts) comes from the WaveX web flasher (index.html,
// https://github.com/uv32-wavex/wavex-uv32, GPL-3.0), adapted. The loader and link steps follow
// tools/wx.py (Hacked Edition, by PU2TQF), which skips the echo of the K-plug cable. GPL-3.0.
import { BAUD, PKG, MAX_BLOCKS, packFrame, loaderAnswer, imageBlocks, checkImage, linkFrame, crc16, ascii, hex } from './wx-proto.js';

export const sleep = ms => new Promise(r => setTimeout(r, ms));

export class Link {
  constructor(port, log = () => {}) {
    this.port = port; this.log = log; this.buf = []; this.waiters = []; this.err = null; this.closed = false; this.lineErrors = 0;
  }
  async open(baud = BAUD) {
    await this.port.open({ baudRate: baud, dataBits: 8, stopBits: 1, parity: 'none', flowControl: 'none', bufferSize: 65536 });
    try { await this.port.setSignals({ dataTerminalReady: true, requestToSend: true }); } catch (e) { /* not every adapter */ }
    this.reader = this.port.readable.getReader();
    this.writer = this.port.writable.getWriter();
    this.pump = this._pump();
  }
  async _pump() {
    for (;;) {
      try {
        for (;;) {
          const { value, done } = await this.reader.read();
          if (done) { this._wake(); return; }
          if (value && value.length) { for (const b of value) this.buf.push(b); this._wake(); }
        }
      } catch (e) {
        if (this.closed) break;
        // a glitch on the line (the radio switched off, say) ends this stream but not the port
        const glitch = /^(BreakError|FramingError|ParityError|BufferOverrunError)$/.test((e && e.name) || '');
        if (!glitch || !this.port.readable || ++this.lineErrors > 2000) { this.err = e; break; }
        try { this.reader.releaseLock(); } catch (e2) { /* already */ }
        await sleep(20);
        if (this.closed) break;
        try { this.reader = this.port.readable.getReader(); } catch (e2) { this.err = e; break; }
      }
    }
    this._wake();
  }
  _wake() { const w = this.waiters; this.waiters = []; for (const f of w) f(); }
  _wait(ms) {
    return new Promise(res => {
      let done = false;
      const fin = () => { if (!done) { done = true; clearTimeout(t); res(); } };
      const t = setTimeout(fin, ms);
      this.waiters.push(fin);
    });
  }
  async read(n, timeoutMs) {
    const deadline = performance.now() + timeoutMs;
    while (this.buf.length < n) {
      if (this.err) throw this.err;
      const left = deadline - performance.now();
      if (left <= 0) break;
      await this._wait(left);
    }
    if (this.err) throw this.err;
    return Uint8Array.from(this.buf.splice(0, Math.min(n, this.buf.length)));
  }
  takeAll() { return Uint8Array.from(this.buf.splice(0)); }
  async drain(ms) { await sleep(ms); return this.takeAll(); }
  async write(bytes) {
    if (this.err) throw this.err;
    await this.writer.write(bytes instanceof Uint8Array ? bytes : Uint8Array.from(bytes));
  }
  async close() {
    this.closed = true;
    try { await this.reader.cancel(); } catch (e) {}
    try { await this.pump; } catch (e) {}
    try { this.reader.releaseLock(); } catch (e) {}
    try { this.writer.releaseLock(); } catch (e) {}
    try { await this.port.close(); } catch (e) {}
  }
}

// ---------------------------------------------------------------------------------------- the update loader
async function loaderFrame(link, ms) {
  const end = performance.now() + ms;
  const win = [];
  while (performance.now() < end) {
    const b = await link.read(1, Math.max(1, end - performance.now()));
    if (!b.length) continue;
    win.push(b[0]);
    if (win.length > 8) win.shift();
    const a = loaderAnswer(win);
    if (a) return a;
  }
  return null;
}

async function loaderCmd(link, cmd, arg, data, ms, tries) {
  const frame = packFrame(cmd, arg, data);
  let st = null;
  for (let i = 0; i < tries; i++) {
    link.takeAll();
    await link.write(frame);
    const r = await loaderFrame(link, ms);
    st = r && r.cmd === cmd ? r.status : null;
    if (st !== null && st !== 0xE1) return st;
    if (i < tries - 1) await link.drain(250);
  }
  return st;
}

// Say "enter update mode" every 30 ms until the loader answers (it does only just after the radio starts).
export async function catchLoader(link, maxMs, cancelled = () => false) {
  const frame = packFrame(0x42, 0, []);
  const t0 = performance.now();
  let tail = [];
  while (performance.now() - t0 < maxMs) {
    if (cancelled()) return null;
    await link.write(frame);
    const got = await link.read(4096, 30);
    if (!got.length) continue;
    tail.push(...got);
    for (let i = 0; i + 8 <= tail.length; i++) {
      if (tail[i] !== 0xAA || tail[i + 1] !== 0x42) continue;
      const a = loaderAnswer(tail.slice(i, i + 8));
      if (a) { await link.drain(120); return a.status; }
    }
    tail = tail.slice(-7);
  }
  return null;
}

const LOADER_ERRORS = { 0xE1: 'quadro danificado', 0xE2: 'bloco fora de ordem', 0xE3: 'falha ao gravar o bloco', 0xE5: 'comando não aceito agora' };

// Flash a WaveX image. ui: { say(text), ask(text), progress(done, total), log(text), cancelled() }.
export async function flash(port, img, ui) {
  const bad = checkImage(img);
  if (bad) throw new Error(bad);
  const link = new Link(port, ui.log);
  await link.open(BAUD);
  try {
    ui.say('Procurando o rádio...');
    let st = await catchLoader(link, 8000, ui.cancelled);
    if (st === null && !ui.cancelled()) {
      ui.ask('Desligue o rádio, espere dois segundos e ligue de novo, normalmente, sem apertar nada. Depois só espere.');
      st = await catchLoader(link, 150000, ui.cancelled);
    }
    if (ui.cancelled()) throw new Error('cancelado');
    if (st === null) throw new Error('o carregador do rádio não respondeu');
    ui.log('carregador respondeu ' + st.toString(16));
    ui.say('Rádio achado. Gravando...');
    const blocks = imageBlocks(img);
    const n = blocks.length;
    if (n > MAX_BLOCKS) throw new Error('imagem grande demais');
    if (await loaderCmd(link, 0x01, 0, ascii('BOOTLOADER'), 2000, 3) !== 0x06) throw new Error('o carregador recusou o início');
    if (await loaderCmd(link, 0x04, 0, [n], 2000, 3) !== 0x06) throw new Error('o carregador recusou a contagem de blocos');
    for (let k = 0; k < n; k++) {
      let stored = false, unanswered = false;
      for (let i = 0; i < 4 && !stored; i++) {
        const s = await loaderCmd(link, 0x03, k, blocks[k], 6000, 1);
        // "out of order" after an unanswered try: the first try was stored, only its answer was lost
        if (s === 0x06 || (s === 0xE2 && unanswered)) stored = true;
        else if (s === null) unanswered = true;
        else if (s !== 0xE3 && s !== 0xE1) throw new Error(`bloco ${k + 1} recusado: ${LOADER_ERRORS[s] || s.toString(16)}`);
        if (!stored) await link.drain(250);
      }
      if (!stored) throw new Error(`bloco ${k + 1} não foi gravado`);
      ui.progress(k + 1, n + 1);
    }
    await loaderCmd(link, 0x45, 0, [], 700, 1);
    ui.say('Gravado. Esperando o rádio iniciar...');
    let text = '';
    const end = performance.now() + 8000;
    while (performance.now() < end && !/chip /.test(text)) {
      const got = await link.read(4096, 200);
      text += Array.from(got, b => (b >= 0x20 && b < 0x7F) || b === 10 ? String.fromCharCode(b) : '').join('');
    }
    ui.progress(n + 1, n + 1);
    const lines = text.split('\n').filter(l => l.includes('#')).map(l => l.slice(l.lastIndexOf('#') + 1).trim()).filter(Boolean);
    for (const l of lines.slice(0, 12)) ui.log('rádio: ' + l);
    return { running: lines.some(l => l.startsWith('chip ')), lines };
  } finally { await link.close(); }
}

// ---------------------------------------------------------------------------------------- the WaveX link (8.5+)
export class WaveX {
  constructor(port, log = () => {}) { this.link = new Link(port, log); this.log = log; }

  async open(cancelled = () => false) {
    await this.link.open(BAUD);
    const lk = this.link;
    let hello = null;
    for (let i = 0; i < 24 && !hello; i++) {
      if (cancelled()) break;
      lk.takeAll();
      await lk.write(new Uint8Array(2048).fill(0xFF));      // the knock: 8.5+ opens the link by itself
      await lk.write(linkFrame('H', 0, []));
      const a = await lk.read(1, 1200);
      if (a.length && a[0] === 0x06) {
        const r = await lk.read(4, 500);
        if (r.length === 4) hello = r;
      }
    }
    if (!hello) { await lk.close(); throw new Error('o rádio não respondeu: ligado, na tela inicial, com WaveX 8.5 ou mais novo?'); }
    this.chip = (hello[0] << 16) | (hello[1] << 8) | hello[2];
    this.status = hello[3];
    for (;;) { await sleep(250); if (!lk.takeAll().length) break; }
    const v = await this.frame('V', 0, [], 600, 7);
    this.ver = v && v[0] >= 8 && v[0] < 30 ? `${v[0]}.${v[1]}` : '8.4 ou anterior';
    if (v && v[0] >= 8 && v[0] < 30) this.nchan = v[3] | (v[4] << 8);
    return this;
  }

  async frame(cmd, addr, data, ms = 600, more = 0) {
    const f = linkFrame(cmd, addr, data), lk = this.link;
    for (let i = 0; i < 3; i++) {
      lk.takeAll();
      await lk.write(f);
      const a = await lk.read(1, ms);
      if (a.length && a[0] === 0x06) {
        if (!more) return new Uint8Array(0);
        const rest = await lk.read(more, 800);
        if (rest.length === more) return rest;
        continue;
      }
      if (a.length && a[0] === 0x15) {
        const why = String.fromCharCode(...(await lk.read(1, 300)));
        if (why === 'C') continue;
        throw new Error(`o rádio recusou ${cmd} em ${addr.toString(16)}: ${why}`);
      }
    }
    return null;
  }

  async read(addr, n, prog, cancelled = () => false) {
    const out = new Uint8Array(n);
    for (let a = 0; a < n;) {
      if (cancelled()) throw new Error('cancelado');
      const k = Math.min(256, n - a);
      let ok = false;
      for (let t = 0; t < 4 && !ok; t++) {
        const r = await this.frame('R', addr + a, [k >> 8, k & 0xFF], 800, k + 2);
        if (r && crc16(r.subarray(0, k)) === ((r[k] << 8) | r[k + 1])) { out.set(r.subarray(0, k), a); ok = true; }
      }
      if (!ok) throw new Error(`leitura parou em ${(addr + a).toString(16)}`);
      a += k;
      if (prog) prog(a, n);
    }
    return out;
  }

  async erase(addr) {
    if (await this.frame('E', addr, [], 2500) === null) throw new Error(`apagar ${addr.toString(16)} falhou`);
  }

  // Erase, write every page, the 16-byte head last (a cut transfer leaves no valid block). whole: bytes to erase
  // (wx.py write_block's whole), when the area is bigger than the image (satellites: 0x8000).
  async writeBlock(base, img, prog, whole) {
    const sectors = Math.ceil(Math.max(whole || 0, img.length) / 4096), pages = Math.ceil(img.length / 256);
    for (let s = 0; s < sectors; s++) await this.erase(base + s * 4096);
    for (let pg = 0; pg < pages; pg++) {
      const lo = pg === 0 ? 16 : pg * 256, hi = Math.min(img.length, (pg + 1) * 256);
      if (hi > lo && await this.frame('W', base + lo, img.subarray(lo, hi), 1200) === null) throw new Error(`gravação parou na página ${pg}`);
      if (prog) prog(pg + 1, pages + 1);
    }
    if (await this.frame('W', base, img.subarray(0, 16), 1200) === null) throw new Error('não deu para gravar o cabeçalho');
    if (prog) prog(pages + 1, pages + 1);
  }

  async writeRaw(base, data, prog) {
    const sectors = Math.ceil(data.length / 4096), pages = Math.ceil(data.length / 256);
    for (let s = 0; s < sectors; s++) await this.erase(base + s * 4096);
    for (let pg = 0; pg < pages; pg++) {
      if (await this.frame('W', base + pg * 256, data.subarray(pg * 256, (pg + 1) * 256), 1200) === null) throw new Error(`gravação parou na página ${pg}`);
      if (prog) prog(pg + 1, pages);
    }
  }

  async theme(n) { return this.frame('T', 0, [n], 1500); }

  async close() {
    try { await this.frame('Q', 0, [], 600); } catch (e) { /* the radio may already be gone */ }
    await this.link.close();
  }
}

export { hex, PKG };
