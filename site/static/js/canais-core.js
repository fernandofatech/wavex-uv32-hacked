// canais-core.js: o que o editor de canais e a lista de repetidoras fazem sem rádio nem página (o Node testa tudo
// aqui: site/tests/canais-core.test.mjs). O mesmo arquivo nos dois sites da Hacked Edition.
//
// Um canal, aqui, é uma linha no jeito do CSV do CHIRP (chirp_common.Memory.CSV_FORMAT), com as frequências em
// unidades de 10 Hz (inteiros, sem erro de arredondamento):
//   { loc, name, freq, duplex: ''|'+'|'-'|'split'|'off', offset, tone: ''|'Tone'|'TSQL'|'DTCS'|'Cross',
//     rtone, ctone, dtcs, pol, mode: 'FM'|'NFM'|'AM'|'USB', power: ''|'High'|'Mid'|'Low', skip, zone, comment }
// Cada rádio converte do seu formato para este e de volta (canais-mini.js, canais-uv32.js).

// As faixas em que a Hacked Edition transmite (Brasil, radioamador): 144-148 e 430-440 MHz.
export const TX_BANDS = [[14400000, 14800000], [43000000, 44000000]];
export const CSV_HEAD = ['Location', 'Name', 'Frequency', 'Duplex', 'Offset', 'Tone', 'rToneFreq', 'cToneFreq',
  'DtcsCode', 'DtcsPolarity', 'Mode', 'TStep', 'Skip', 'Power', 'Comment', 'URCALL', 'RPT1CALL', 'RPT2CALL', 'DVCODE'];
export const CTCSS = [67.0, 69.3, 71.9, 74.4, 77.0, 79.7, 82.5, 85.4, 88.5, 91.5, 94.8, 97.4, 100.0, 103.5, 107.2,
  110.9, 114.8, 118.8, 123.0, 127.3, 131.8, 136.5, 141.3, 146.2, 151.4, 156.7, 159.8, 162.2, 165.5, 167.9, 171.3,
  173.8, 177.3, 179.9, 183.5, 186.2, 189.9, 192.8, 196.6, 199.5, 203.5, 206.5, 210.7, 218.1, 225.7, 229.1, 233.6,
  241.8, 250.3, 254.1];
export const MODES = ['FM', 'NFM', 'AM', 'USB'];
export const TONES = ['', 'Tone', 'TSQL', 'DTCS'];

// "146.52", "146,520", "146.520 MHz" -> 14652000 (10 Hz). 0 quando não é um número.
export function parseMhz(text) {
  const s = String(text ?? '').trim().replace(',', '.').replace(/\s*mhz$/i, '');
  if (!/^\d{1,4}(\.\d{0,6})?$/.test(s)) return 0;
  const [i, d = ''] = s.split('.');
  return Number(i) * 100000 + Number((d + '00000').slice(0, 5));
}

export function mhzText(f10, casas = 5) {
  if (!f10) return '';
  const s = (f10 / 1e5).toFixed(casas);
  return casas > 3 ? s.replace(/0{1,2}$/, '') : s;
}

// CSV (RFC 4180): aspas, vírgulas e quebras de linha dentro de aspas, \r\n ou \n.
export function csvRows(text) {
  const rows = [];
  let row = [], cell = '', quoted = false;
  const s = String(text ?? '').replace(/^﻿/, '');
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (quoted) {
      if (c === '"' && s[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') quoted = false; else cell += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') { row.push(cell); cell = ''; } else if (c === '\n' || c === '\r') {
      if (c === '\r' && s[i + 1] === '\n') i++;
      row.push(cell); cell = '';
      if (row.length > 1 || row[0] !== '') rows.push(row);
      row = [];
    } else cell += c;
  }
  row.push(cell);
  if (row.length > 1 || row[0] !== '') rows.push(row);
  return rows;
}

export function csvCell(v) {
  const s = String(v ?? '');
  return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

export function emptyRow(over = {}) {
  return { loc: 0, name: '', freq: 0, duplex: '', offset: 0, tone: '', rtone: 88.5, ctone: 88.5, dtcs: '023',
    pol: 'NN', mode: 'FM', power: '', skip: false, zone: '', comment: '', ...over };
}

function nearestTone(v) {
  const n = parseFloat(String(v ?? '').replace(',', '.'));
  if (!Number.isFinite(n)) return 88.5;
  let best = CTCSS[0];
  for (const t of CTCSS) if (Math.abs(t - n) < Math.abs(best - n)) best = t;
  return Math.abs(best - n) < 0.7 ? best : 88.5;
}

// Um CSV do CHIRP (o "Generic CSV") -> linhas. Aceita colunas em qualquer ordem e Frequency com vírgula.
export function chirpToRows(text) {
  const rows = csvRows(text);
  if (!rows.length) throw new Error('empty');
  const head = rows.shift().map(h => h.trim().toLowerCase());
  if (!['frequency'].every(k => head.includes(k))) throw new Error('not-chirp');
  const get = (r, k) => (head.indexOf(k) >= 0 ? String(r[head.indexOf(k)] ?? '').trim() : '');
  const out = [];
  for (const r of rows) {
    const freq = parseMhz(get(r, 'frequency'));
    if (!freq) continue;
    let duplex = get(r, 'duplex').toLowerCase();
    if (!['', '+', '-', 'split', 'off'].includes(duplex)) duplex = '';
    const tone = { tone: 'Tone', tsql: 'TSQL', dtcs: 'DTCS', cross: 'Cross' }[get(r, 'tone').toLowerCase()] || '';
    let mode = get(r, 'mode').toUpperCase();
    if (!MODES.includes(mode)) mode = 'FM';
    const pw = get(r, 'power').toLowerCase(), w = parseFloat(pw);
    const power = /low|baixa|^l$/.test(pw) ? 'Low' : /mid|med/.test(pw) ? 'Mid' : /high|alta|^h$/.test(pw) ? 'High'
      : Number.isFinite(w) ? (w < 2 ? 'Low' : w < 4 ? 'Mid' : 'High') : '';
    const code = get(r, 'dtcscode').replace(/\D/g, '');
    out.push(emptyRow({
      loc: parseInt(get(r, 'location'), 10) || 0, name: head.indexOf('name') >= 0 ? String(r[head.indexOf('name')] ?? '') : '', freq, duplex,
      offset: parseMhz(get(r, 'offset')) || 0, tone, rtone: nearestTone(get(r, 'rtonefreq')),
      ctone: nearestTone(get(r, 'ctonefreq')), dtcs: code ? code.padStart(3, '0').slice(-3) : '023',
      pol: /^[NR]{2}$/i.test(get(r, 'dtcspolarity')) ? get(r, 'dtcspolarity').toUpperCase() : 'NN',
      mode, power, skip: get(r, 'skip').toUpperCase() === 'S', zone: get(r, 'zone'), comment: get(r, 'comment'),
    }));
  }
  return out;
}

export function rowsToChirp(rows) {
  const lines = [CSV_HEAD.join(',')];
  rows.forEach((r, i) => {
    lines.push([
      r.loc || i + 1, r.name, (r.freq / 1e5).toFixed(6), r.duplex, ((r.offset || 0) / 1e5).toFixed(6), r.tone,
      Number(r.rtone || 88.5).toFixed(1), Number(r.ctone || 88.5).toFixed(1), r.dtcs || '023', r.pol || 'NN',
      r.mode || 'FM', '5.00', r.skip ? 'S' : '', { High: '5.0W', Mid: '3.0W', Low: '1.0W' }[r.power] || '', r.comment || '',
      '', '', '', '',
    ].map(csvCell).join(','));
  });
  return lines.join('\r\n') + '\r\n';
}

// A frequência em que o canal transmite (10 Hz), ou 0 se ele não transmite.
export function txOf(r) {
  if (r.duplex === 'off') return 0;
  if (r.duplex === '+') return r.freq + (r.offset || 0);
  if (r.duplex === '-') return r.freq - (r.offset || 0);
  if (r.duplex === 'split') return r.offset || 0;
  return r.freq;
}

export function inTxBand(f) { return TX_BANDS.some(([lo, hi]) => f >= lo && f <= hi); }

// Problemas de uma linha: erros (não dá para gravar) e notas (o que mudou ou o que o rádio vai fazer).
// limites: { rxMin, rxMax, nameMax } do rádio.
export function checkRow(r, lim = {}) {
  const erros = [], notas = [];
  const { rxMin = 1800000, rxMax = 130000000, nameMax = 12 } = lim;
  if (!r.freq) erros.push('no-freq');
  else if (r.freq < rxMin || r.freq > rxMax) erros.push('rx-range');
  if (r.name && r.name.length > nameMax) erros.push('name-long');
  if (/[^\x20-\x7E]/.test(r.name || '')) erros.push('name-ascii');
  const tx = txOf(r);
  if (tx && !inTxBand(tx)) notas.push('tx-out');
  if (!tx) notas.push('rx-only');
  return { erros, notas };
}

// Regra da Hacked Edition: transmissão só em 144-148 e 430-440 MHz. Um canal que transmitiria fora vira só
// recepção (duplex "off"). Devolve quantos mudaram; cada um ganha r.forced = true.
export function enforceTx(rows) {
  let n = 0;
  for (const r of rows) {
    const tx = txOf(r);
    if (tx && !inTxBand(tx)) { r.duplex = 'off'; r.forced = true; n++; }
  }
  return n;
}

// ---------------------------------------------------------------------------------- repetidoras (dados/)
// Uma repetidora do repetidoras-br.json -> linha do editor.
export function repeaterRow(p, loc = 0) {
  const s = Math.round(p.s * 1e5), e = p.e ? Math.round(p.e * 1e5) : 0;
  const off = e ? Math.abs(e - s) : 0;
  const base = String(p.i || 'RPT ' + p.m).normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase()
    .replace(/[^A-Z0-9 ./-]/g, '').slice(0, 12).trim();
  return emptyRow({ loc, name: base, freq: s, duplex: !off ? '' : e > s ? '+' : '-', offset: off,
    comment: `${p.m}/${p.uf}` });
}

export function filterRepeaters(list, { uf = '', faixa = '', texto = '' } = {}) {
  const t = texto.trim().toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  return list.filter(p => (!uf || p.uf === uf) && (!faixa || p.f === faixa) &&
    (!t || `${p.m} ${p.i} ${p.s}`.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').includes(t)));
}
