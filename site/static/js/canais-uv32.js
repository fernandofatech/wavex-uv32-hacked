// canais-uv32.js: o UV-32 (WaveX Hacked Edition) no editor de canais. A lista de canais fica no chip de memória em
// 0x1F0000 (docs/HARDWARE.md): "CHXB", a contagem (32 bits), 8 bytes livres, e um registro de 28 bytes por canal, a
// estrutura Chan de src/chans.h. O registro sai como tools/wx.py channels o monta (chan_from_row, chx_image); o
// teste compara byte a byte com o Python (site/tests/canais-uv32.test.mjs). Sem página nem cabo.
import { CTCSS, txOf, emptyRow } from './canais-core.js';

export const CHX = 0x1F0000, ZON = 0x1F8000, CHX_MAX = 1000, REC = 28;
const F_SKIP = 1, F_NOTX = 2, F_DCS = 4;

// a imagem da área de canais (Uint8Array a partir de 0x1F0000) -> registros, ou null se não há lista
export function decodeChx(b) {
  if (!b || b.length < 16 || b[0] !== 0x43 || b[1] !== 0x48 || b[2] !== 0x58 || b[3] !== 0x42) return null;
  const dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  const n = dv.getUint32(4, true);
  if (n < 1 || n > CHX_MAX || 16 + n * REC > b.length) return null;
  const out = [];
  for (let i = 0; i < n; i++) {
    const o = 16 + i * REC;
    let name = '';
    for (let k = 0; k < 12 && b[o + 14 + k]; k++) name += String.fromCharCode(b[o + 14 + k]);
    out.push({ f: dv.getUint32(o, true), shift: dv.getInt32(o + 4, true), num: dv.getUint16(o + 8, true),
      dcs: dv.getUint16(o + 10, true), tone: b[o + 12], flags: b[o + 13], name, zone: b[o + 26], mp: b[o + 27] });
  }
  return out;
}

export function encodeChx(recs) {
  const out = new Uint8Array(16 + REC * recs.length);
  const dv = new DataView(out.buffer);
  out.set([0x43, 0x48, 0x58, 0x42]);
  dv.setUint32(4, recs.length, true);
  recs.forEach((c, i) => {
    const o = 16 + REC * i;
    dv.setUint32(o, c.f >>> 0, true); dv.setInt32(o + 4, c.shift | 0, true); dv.setUint16(o + 8, c.num, true);
    dv.setUint16(o + 10, c.dcs, true); out[o + 12] = c.tone; out[o + 13] = c.flags;
    for (let k = 0; k < Math.min(11, c.name.length); k++) out[o + 14 + k] = c.name.charCodeAt(k) & 0x7F;
    out[o + 26] = c.zone; out[o + 27] = c.mp;
  });
  return out;
}

// "WXZN" e 15 nomes de 12 bytes
export function decodeZones(b) {
  if (!b || b.length < 4 + 15 * 12 || String.fromCharCode(b[0], b[1], b[2], b[3]) !== 'WXZN') return [];
  const out = [];
  for (let i = 0; i < 15; i++) {
    let s = '';
    for (let k = 0; k < 12 && b[4 + 12 * i + k] && b[4 + 12 * i + k] !== 0xFF; k++) s += String.fromCharCode(b[4 + 12 * i + k]);
    out.push(s.trim());
  }
  return out;
}

const MODE = ['FM', 'FM', 'NFM', 'AM', 'USB'];
const POWER = ['', 'Low', 'Mid', 'High'];
const tonoHz = i => CTCSS[i - 1] || 88.5;
const tonoNum = hz => { const i = CTCSS.findIndex(t => Math.abs(t - hz) < 0.7); return i < 0 ? 0 : i + 1; };

export function toRow(c, i, zonas = []) {
  const r = emptyRow({ loc: i + 1, slot: i, slotLabel: String(c.num || i + 1), name: c.name, freq: c.f,
    mode: MODE[c.mp >> 2] || 'FM', power: POWER[c.mp & 3], skip: !!(c.flags & F_SKIP), zone: String(c.zone || 0),
    zoneName: zonas[c.zone - 1] || '', rec: c });
  if (c.flags & F_NOTX) r.duplex = 'off';
  else if (c.shift) { r.duplex = c.shift > 0 ? '+' : '-'; r.offset = Math.abs(c.shift); }
  if (c.flags & F_DCS) { r.tone = 'DTCS'; r.dtcs = (c.dcs & 0x1FF).toString(8).padStart(3, '0'); }
  else if (c.dcs >> 9) { r.tone = 'TSQL'; r.ctone = tonoHz(c.dcs >> 9); }
  else if (c.tone) { r.tone = 'Tone'; r.rtone = tonoHz(c.tone); }
  return r;
}

// linha -> registro, com as mesmas regras de tools/wx.py chan_from_row
export function fromRow(r, num) {
  const f = r.freq;
  const tx = txOf(r);
  let shift = 0, tone = 0, flags = 0, dcs = 0;
  if (r.duplex === '+' || r.duplex === '-') shift = r.duplex === '+' ? r.offset : -r.offset;
  else if (r.duplex === 'split' && r.offset) shift = r.offset - f;
  if (r.rec && !r.toneDirty) { tone = r.rec.tone; dcs = r.rec.dcs; flags = r.rec.flags & ~(F_SKIP | F_NOTX); }
  else if (r.tone === 'Tone') { tone = tonoNum(r.rtone); flags |= 8; }
  else if (r.tone === 'TSQL') { tone = tonoNum(r.ctone); flags |= 8; dcs |= tone << 9; }
  else if (r.tone === 'DTCS') { flags |= F_DCS | 8 | 16; dcs = parseInt(r.dtcs, 8) || 0; }
  if (r.skip) flags |= F_SKIP;
  if (!tx || r.duplex === 'off') flags |= F_NOTX;
  const mhz = f / 1e5;
  const air = (mhz >= 108 && mhz < 137) || (mhz >= 225 && mhz < 400);
  const mbits = r.mode === 'FM' && air ? 0 : { FM: 1, NFM: 2, AM: 3, USB: 4 }[r.mode] || 0;
  const pbits = { Low: 1, Mid: 2, High: 3 }[r.power] || 0;
  const name = String(r.name || '').replace(/;/g, ',').replace(/[^\x20-\x7E]/g, '?').slice(0, 11);
  return { num, f, shift, tone, flags, dcs, name, zone: Math.max(0, Math.min(15, parseInt(r.zone, 10) || 0)), mp: pbits | mbits << 2 };
}

export function image(rows) {
  if (rows.length > CHX_MAX) throw new Error('full');
  return encodeChx(rows.map((r, i) => fromRow(r, i + 1)));
}

// backup do assistente (os 2 MB do chip) -> linhas
export function open(bytes) {
  if (bytes.length !== 0x200000) throw new Error('not-bin');
  const lista = decodeChx(bytes.subarray(CHX, CHX + 16 + CHX_MAX * REC));
  const zonas = decodeZones(bytes.subarray(ZON, ZON + 4 + 15 * 12));
  return { rows: (lista || []).map((c, i) => toRow(c, i, zonas)), base: { zonas, vazio: !lista }, zonas };
}

export const limits = { rxMin: 10000000, rxMax: 59999999, nameMax: 11, count: CHX_MAX };
