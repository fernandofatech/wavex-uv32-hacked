// wx-proto.js: the bytes the UV-32 expects, with no serial port and no page (so Node can test them).
//
// A port to JavaScript of tools/wx.py (Hacked Edition, by PU2TQF) and of the frame code of the WaveX web
// flasher (index.html, https://github.com/uv32-wavex/wavex-uv32, GPL-3.0). This file is GPL-3.0 as well.
// The protocol is described in docs/HARDWARE.md.

export const BAUD = 115200;
export const PKG = 1024;                 // the loader stores programs in 1024-byte blocks
export const MAX_BLOCKS = 120;           // 120 KB at most
export const BASE = { PIC: 0x180000, STU: 0x1A6000, SAX: 0x1A8000, RPX: 0x1B0000, LOG: 0x170000, CHX: 0x1F0000, ZON: 0x1F8000 };
export const FLASH_SIZE = 0x200000;      // the memory chip: 2 MB
export const STUDIO_LEN = 0xDA;
export const PIC_W = 240, PIC_H = 320;

// CRC-16/XMODEM (poly 0x1021, start 0), used by both the loader and the link.
export function crc16(bytes) {
  let crc = 0;
  for (const b of bytes) {
    crc ^= b << 8;
    for (let i = 0; i < 8; i++) crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) & 0xFFFF : (crc << 1) & 0xFFFF;
  }
  return crc;
}

export function ascii(s) { return Uint8Array.from(s, c => c.charCodeAt(0) & 0xFF); }
export function hex(bytes) { return Array.from(bytes, b => b.toString(16).padStart(2, '0')).join(' '); }

// ---------------------------------------------------------------------------------------- the update loader
// Frame: AA cmd arg lenHi lenLo data... crcHi crcLo EF, the CRC over cmd..data.
export function packFrame(cmd, arg, data = []) {
  const body = new Uint8Array(4 + data.length);
  body[0] = cmd; body[1] = arg; body[2] = (data.length >> 8) & 0xFF; body[3] = data.length & 0xFF;
  body.set(data, 4);
  const crc = crc16(body);
  const out = new Uint8Array(body.length + 4);
  out[0] = 0xAA; out.set(body, 1);
  out[out.length - 3] = crc >> 8; out[out.length - 2] = crc & 0xFF; out[out.length - 1] = 0xEF;
  return out;
}

// The loader un-scrambles the middle blocks before storing them: blocks 0 and 1 and the last two go as
// they are; of the others, number % 3 == 1 is XORed with "KDHT", == 2 with "RBGI", byte by byte, except
// bytes equal to 00, FF, the key byte or its inverse. Changes `block` in place and returns it.
const KEYS = { 1: [0x4B, 0x44, 0x48, 0x54], 2: [0x52, 0x42, 0x47, 0x49] };
export function scramble(block, k, n) {
  const count = n < 2 ? 5 : n;
  if (k < 2 || k >= count - 2 || k % 3 === 0) return block;
  const key = KEYS[k % 3];
  for (let i = 0; i < block.length; i++) {
    const b = block[i], q = key[i & 3];
    if (b !== 0 && b !== 0xFF && b !== q && b !== (q ^ 0xFF)) block[i] = b ^ q;
  }
  return block;
}

// One valid loader answer in the last 8 bytes of `win`: AA cmd status 00 00 crc crc EF with status != 0.
// Status 00 is our own frame coming back (the K-plug cable echoes what is sent), so it is not an answer.
export function loaderAnswer(win) {
  if (win.length < 8) return null;
  const w = win.slice(win.length - 8);
  if (w[0] !== 0xAA || w[7] !== 0xEF || w[3] || w[4] || !w[2]) return null;
  if (crc16(w.slice(1, 5)) !== ((w[5] << 8) | w[6])) return null;
  return { cmd: w[1], status: w[2] };
}

// The blocks to send for an image: 1024 bytes each, the last filled up with FF, scrambled.
export function imageBlocks(img) {
  const n = Math.ceil(img.length / PKG);
  const out = [];
  for (let k = 0; k < n; k++) {
    const block = new Uint8Array(PKG).fill(0xFF);
    block.set(img.subarray(k * PKG, Math.min(img.length, (k + 1) * PKG)));
    out.push(scramble(block, k, n));
  }
  return out;
}

// Is this a UV-32 program? Stack pointer in RAM, entry point odd (Thumb), at most 120 KB.
export function checkImage(img) {
  if (!(img instanceof Uint8Array) || img.length < 8) return 'arquivo vazio ou curto demais';
  if (img.length > PKG * MAX_BLOCKS) return 'maior que 120 KB: não é um firmware do UV-32';
  const dv = new DataView(img.buffer, img.byteOffset, img.byteLength);
  const sp = dv.getUint32(0, true), entry = dv.getUint32(4, true);
  if (((sp & 0x2FFE0000) >>> 0) !== 0x20000000 || !(entry & 1)) return 'não parece um firmware do UV-32';
  if (findOnce(img, 'WXCF') < 0) return 'não é um firmware WaveX (bloco WXCF ausente)';
  return null;
}

function findOnce(img, magic) {
  const m = ascii(magic);
  let at = -1;
  for (let i = 0; i + 4 <= img.length; i++)
    if (img[i] === m[0] && img[i + 1] === m[1] && img[i + 2] === m[2] && img[i + 3] === m[3]) {
      if (at >= 0) return -2;
      at = i;
    }
  return at;
}

// The build choices block "WXCF": apps hidden (bit mask) and flags. Flag 1 = listen only. Flag 2 (the
// factory transmit range) is never set by this page. Returns a patched copy.
export function patchCfg(img, { hide = 0, listenOnly = false } = {}) {
  const at = findOnce(img, 'WXCF');
  if (at < 0) throw new Error('bloco WXCF não encontrado exatamente uma vez');
  const out = img.slice();
  const dv = new DataView(out.buffer, out.byteOffset, out.byteLength);
  dv.setUint32(at + 4, hide >>> 0, true);
  dv.setUint32(at + 8, listenOnly ? 1 : 0, true);
  return out;
}

// ---------------------------------------------------------------------------------------- the WaveX link
// Frame: 5A A5 cmd addr24 (big end) len16 (big end) data crc16 (big end, over cmd..data).
export function linkFrame(cmd, addr, data = []) {
  const body = new Uint8Array(6 + data.length);
  body[0] = typeof cmd === 'string' ? cmd.charCodeAt(0) : cmd;
  body[1] = (addr >> 16) & 0xFF; body[2] = (addr >> 8) & 0xFF; body[3] = addr & 0xFF;
  body[4] = (data.length >> 8) & 0xFF; body[5] = data.length & 0xFF;
  body.set(data, 6);
  const c = crc16(body);
  const out = new Uint8Array(body.length + 4);
  out[0] = 0x5A; out[1] = 0xA5; out.set(body, 2);
  out[out.length - 2] = c >> 8; out[out.length - 1] = c & 0xFF;
  return out;
}

// ---------------------------------------------------------------------------------------- Studio
export const COLOUR_ORDER = ['background', 'topbar', 'cards', 'text', 'dim', 'highlight', 'green', 'red', 'cyan', 'blue',
  'yellow', 'meter_empty', 'orange', 'purple', 'groups', 'topband', 'chosen', 'accent'];

export function rgb565(hexcol) {
  const h = hexcol.replace('#', '');
  const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
  return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3);
}

// Only what the radio can show: A-Z, 0-9, space and a few signs; upper case.
export function cleanText(s, max) {
  return (s || '').toUpperCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^A-Z0-9 /.\-]/g, '').slice(0, max);
}

// The 0xDA-byte Studio block, byte for byte as wx.py studio_image().
export function studioImage(s) {
  const b = new Uint8Array(STUDIO_LEN);
  const dv = new DataView(b.buffer);
  b.set(ascii('WXST'), 0);
  b[4] = 1;
  b[5] = (s.colours ? 1 : 0) | (s.picture ? 2 : 0) | (s.call || s.line2 ? 4 : 0);
  b[6] = s.id_minutes || 0;
  const tune = (s.tune || []).slice(0, 16), roger = (s.roger || []).slice(0, 8), chime = (s.chime || []).slice(0, 8);
  b[7] = tune.length; b[8] = roger.length; b[9] = chime.length;
  (s.keys || [0, 0, 0, 0]).slice(0, 4).forEach((k, i) => { b[10 + i] = k; });
  COLOUR_ORDER.forEach((name, i) => dv.setUint16(0x10 + 2 * i, s.colours ? rgb565(s.colours[name]) : 0, true));
  b.set(ascii((s.call || '').slice(0, 11)), 0x34);
  b.set(ascii((s.line2 || '').slice(0, 23)), 0x40);
  for (const [off, notes] of [[0x58, tune], [0x98, roger], [0xB8, chime]])
    notes.forEach(([hz, ms], i) => { dv.setUint16(off + 4 * i, hz, true); dv.setUint16(off + 4 * i + 2, ms, true); });
  dv.setUint16(0xD8, crc16(b.subarray(0, 0xD8)), true);
  return b;
}

// A 240 x 320 picture from RGBA pixels (canvas getImageData), as RGB565 big end, as wx.py picture_bytes().
export function pictureBytes(rgba) {
  if (rgba.length !== PIC_W * PIC_H * 4) throw new Error('a imagem tem de ser 240 x 320');
  const out = new Uint8Array(PIC_W * PIC_H * 2);
  for (let i = 0, o = 0; i < rgba.length; i += 4, o += 2) {
    const v = ((rgba[i] >> 3) << 11) | ((rgba[i + 1] >> 2) << 5) | (rgba[i + 2] >> 3);
    out[o] = v >> 8; out[o + 1] = v & 0xFF;
  }
  return out;
}

// Is this file a full backup of the memory chip (2 MB)?
export function checkBackup(buf) {
  if (buf.length !== FLASH_SIZE) return `tamanho ${buf.length}, esperado ${FLASH_SIZE}`;
  let ff = 0;
  for (let i = 0; i < buf.length; i += 4096) if (buf[i] === 0xFF) ff++;
  if (ff === buf.length / 4096) return 'o arquivo está todo vazio (FF)';
  return null;
}

// Hacked Edition hx2: o pacote de idiomas (tools/hxlang.py pack) vai para 0x1F9000. Mesmas regras do wx.py lang:
// começa com "WXLG", formato 1 no byte 6 e cabe em 0x7000 bytes. Devolve '' se confere, ou o motivo.
export const LANG_BASE = 0x1F9000, LANG_MAX = 0x7000;
export function checkLang(img) {
  if (!img || img.length < 8) return 'o pacote de idiomas está vazio';
  if (String.fromCharCode(img[0], img[1], img[2], img[3]) !== 'WXLG' || img[6] !== 1) return 'não é um pacote de idiomas (WXLG)';
  if (img.length > LANG_MAX) return 'o pacote de idiomas passa de 0x7000 bytes';
  return '';
}
