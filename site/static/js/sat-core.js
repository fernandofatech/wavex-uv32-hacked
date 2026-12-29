// sat-core.js: passagens de satélite e a imagem SAXB do UV-32, no navegador. Tradução direta de passes_for,
// sax_image, locator, read_tles e tone_no do tools/wx.py (Hacked Edition, PU2TQF, GPL-3.0): mesmos passos, mesmas
// contas e o arredondamento do Python (metade vai para o par), para sair byte a byte o mesmo arquivo.
// O SGP4 é o do satellite.js (MIT, vendor/satellite.js), o mesmo algoritmo do Vallado que o pacote sgp4 do Python usa.
import { twoline2satrec } from './vendor/satellite.js/io.js';
import { sgp4 } from './vendor/satellite.js/propagation/sgp4.js';

export const SAX = 0x1A8000;            // área de satélites no chip de memória
export const SAX_AREA = 0x8000;         // o wx.py apaga 32 KB (8 setores) antes de gravar
export const MAX_SATS = 16, MAX_PASSES = 890;
export const MODOS = { FM: 1, NFM: 2, AM: 3, USB: 4 };
export const TONES = [67.0, 69.3, 71.9, 74.4, 77.0, 79.7, 82.5, 85.4, 88.5, 91.5, 94.8, 97.4, 100.0, 103.5, 107.2, 110.9,
  114.8, 118.8, 123.0, 127.3, 131.8, 136.5, 141.3, 146.2, 151.4, 156.7, 159.8, 162.2, 165.5, 167.9,
  171.3, 173.8, 177.3, 179.9, 183.5, 186.2, 189.9, 192.8, 196.6, 199.5, 203.5, 206.5, 210.7, 218.1,
  225.7, 229.1, 233.6, 241.8, 250.3, 254.1];

const D2R = Math.PI / 180, R2D = 180 / Math.PI;     // math.radians / math.degrees do CPython
const pymod = (a, b) => ((a % b) + b) % b;

// round() do Python: metade vai para o número par
export function pyRound(x) {
  const f = Math.floor(x), d = x - f;
  if (d > 0.5) return f + 1;
  if (d < 0.5) return f;
  return f % 2 === 0 ? f : f + 1;
}

// Localizador Maidenhead -> [lat, lon], centro do quadrado (4 ou 6 caracteres)
export function locator(loc) {
  loc = String(loc).trim();
  if (!/^[A-Ra-r]{2}[0-9]{2}([A-Xa-x]{2})?$/.test(loc)) throw new Error('localizador inválido');
  let lon = (loc.toUpperCase().charCodeAt(0) - 65) * 20 - 180 + Number(loc[2]) * 2;
  let lat = (loc.toUpperCase().charCodeAt(1) - 65) * 10 - 90 + Number(loc[3]);
  if (loc.length >= 6) {
    lon += (loc.toLowerCase().charCodeAt(4) - 97) * 5 / 60 + 2.5 / 60;
    lat += (loc.toLowerCase().charCodeAt(5) - 97) * 2.5 / 60 + 1.25 / 60;
  } else { lon += 1; lat += 0.5; }
  return [lat, lon];
}

// lat/lon -> localizador de 6 caracteres (só para mostrar)
export function toLocator(lat, lon) {
  const A = 'ABCDEFGHIJKLMNOPQR', a = 'abcdefghijklmnopqrstuvwx';
  const x = Math.min(359.9999, Math.max(0, lon + 180)), y = Math.min(179.9999, Math.max(0, lat + 90));
  return A[Math.floor(x / 20)] + A[Math.floor(y / 10)] + Math.floor((x % 20) / 2) + Math.floor(y % 10)
    + a[Math.floor((x % 2) * 12)] + a[Math.floor((y % 1) * 24)];
}

// Texto de TLE (3 linhas por satélite) -> Map com o nome e o número NORAD apontando para [linha1, linha2]
export function readTles(text) {
  const out = new Map();
  const lines = String(text).split(/\r?\n/).map(l => l.replace(/\s+$/, '')).filter(l => l.trim());
  for (let i = 0; i < lines.length - 2; i++) {
    if (lines[i + 1].startsWith('1 ') && lines[i + 2].startsWith('2 ')) {
      out.set(lines[i].trim(), [lines[i + 1], lines[i + 2]]);
      out.set(parseInt(lines[i + 2].slice(2, 7), 10), [lines[i + 1], lines[i + 2]]);
    }
  }
  return out;
}

// Época de um TLE (linha 1) em milissegundos Unix
export function tleEpoch(l1) {
  const yy = parseInt(l1.slice(18, 20), 10), dias = parseFloat(l1.slice(20, 32));
  return Date.UTC(yy < 57 ? 2000 + yy : 1900 + yy, 0, 1) + (dias - 1) * 86400000;
}

export function toneNo(hz) {
  const v = parseFloat(hz);
  if (!Number.isFinite(v)) return 0;
  let best = 0;
  for (let i = 1; i < 50; i++) if (Math.abs(TONES[i] - v) < Math.abs(TONES[best] - v)) best = i;
  return Math.abs(TONES[best] - v) < 0.7 ? best + 1 : 0;
}

// Passagens de um satélite: início, duração, elevação máxima, 9 pontos (azimute, elevação, variação da distância em m/s)
export function passesFor(sat, lat, lon, altM, t0, days, minEl) {
  const rec = twoline2satrec(sat.tle[0], sat.tle[1]);
  const a = 6378.137, f = 1 / 298.257223563;
  const e2 = f * (2 - f);
  const la = lat * D2R, lo = lon * D2R;
  const N = a / Math.sqrt(1 - e2 * Math.sin(la) ** 2);
  const h = altM / 1000;
  const obs = [(N + h) * Math.cos(la) * Math.cos(lo), (N + h) * Math.cos(la) * Math.sin(lo), (N * (1 - e2) + h) * Math.sin(la)];
  const sl = Math.sin(la), cl = Math.cos(la), so = Math.sin(lo), co = Math.cos(lo);
  const JD0 = 2440587.5;             // jday(1970, 1, 1, 0, 0, 0)

  function gmst(jd) {
    const t = (jd - 2451545.0) / 36525;
    const g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3;
    return (pymod(g, 86400) / 240) * D2R;
  }

  function look(unix) {
    const fr = 0 + unix / 86400;
    const r = sgp4(rec, ((JD0 - rec.jdsatepoch) + fr) * 1440);
    if (!r || !r.position || rec.error) return null;
    const p = r.position;
    const g = gmst(JD0 + fr);
    const x = p.x * Math.cos(g) + p.y * Math.sin(g);
    const y = -p.x * Math.sin(g) + p.y * Math.cos(g);
    const z = p.z;
    const dx = x - obs[0], dy = y - obs[1], dz = z - obs[2];
    const e = -so * dx + co * dy;
    const n = -sl * co * dx - sl * so * dy + cl * dz;
    const up = cl * co * dx + cl * so * dy + sl * dz;
    const rng = Math.sqrt(dx * dx + dy * dy + dz * dz);
    return [pymod(Math.atan2(e, n) * R2D + 360, 360), Math.asin(up / rng) * R2D, rng];
  }

  const el = t => { const v = look(t); return v ? v[1] : -90; };

  function cross(a0, b0) {
    let a1 = a0, b1 = b0;
    for (let i = 0; i < 20; i++) {
      const m = (a1 + b1) / 2;
      if ((el(a1) > 0) === (el(m) > 0)) a1 = m; else b1 = m;
    }
    return (a1 + b1) / 2;
  }

  const out = [], end = t0 + days * 86400;
  let prev = el(t0), rise = el(t0) > 0 ? t0 : null, t = t0 + 20;
  while (t <= end) {
    const e = el(t);
    if (prev <= 0 && 0 < e) {
      rise = cross(t - 20, t);
    } else if (prev > 0 && 0 >= e && rise !== null) {
      const st = cross(t - 20, t);
      const dur = st - rise;
      const pts = [];
      for (let i = 0; i < 9; i++) {
        const ts = rise + dur * i / 8;
        const [az, elv] = look(ts);
        const rr = (look(ts + 0.5)[2] - look(ts - 0.5)[2]) * 1000;
        pts.push([az, Math.max(0.0, elv), rr]);
      }
      let mx = -Infinity;
      for (let x = Math.trunc(rise); x < Math.trunc(st) + 1; x += 5) mx = Math.max(mx, el(x));
      if (mx >= minEl && 60 <= dur && dur < 65000) out.push({ t: pyRound(rise), dur: pyRound(dur), max: mx, pts });
      rise = null;
    }
    prev = e;
    t += 20;
  }
  return out;
}

// A imagem SAXB do rádio, igual à de sax_image do wx.py. sats: [{name, down, up, tone, mode, tle: [l1, l2]}]
export function saxImage(sats, lat, lon, t0, days, minEl, altM = 0) {
  sats = sats.slice(0, MAX_SATS);
  let allp = [];
  sats.forEach((s, i) => { for (const p of passesFor(s, lat, lon, altM, t0, days, minEl)) { p.sat = i; allp.push(p); } });
  allp.sort((p, q) => p.t - q.t);                     // estável, como o sort do Python
  allp = allp.slice(0, MAX_PASSES);
  const out = new Uint8Array(400 + 36 * allp.length);
  const dv = new DataView(out.buffer);
  out.set([0x53, 0x41, 0x58, 0x42], 0);               // SAXB
  dv.setUint32(4, Math.trunc(t0), true);
  dv.setUint16(8, allp.length, true);
  dv.setUint16(10, sats.length, true);
  sats.forEach((s, i) => {
    const o = 16 + 24 * i;
    const nm = String(s.name).slice(0, 7);
    for (let k = 0; k < nm.length; k++) {
      const c = nm.charCodeAt(k);
      if (c > 127) throw new Error(`nome com acento ou símbolo: ${s.name}`);
      out[o + k] = c;
    }
    dv.setUint32(o + 8, pyRound(s.down * 1e5), true);
    dv.setUint32(o + 12, pyRound((s.up || 0) * 1e5), true);
    out[o + 16] = s.tone ? toneNo(s.tone) : 0;
    out[o + 17] = MODOS[s.mode || ''] || 0;
  });
  allp.forEach((p, i) => {
    const o = 400 + 36 * i;
    dv.setUint32(o, p.t, true);
    dv.setUint16(o + 4, p.dur, true);
    out[o + 6] = p.sat;
    out[o + 7] = Math.min(90, pyRound(p.max));
    p.pts.forEach(([az, elv, rr], j) => {
      out[o + 8 + j] = pymod(pyRound(az / 2), 180);
      out[o + 17 + j] = Math.min(90, pyRound(elv));
      dv.setInt8(o + 26 + j, Math.max(-127, Math.min(127, pyRound(rr / 60))));
    });
  });
  return { img: out, passes: allp };
}

// Lê de volta o resumo de uma imagem SAXB (para conferir um arquivo ou o que está no rádio)
export function readSax(img) {
  if (img.length < 400 || String.fromCharCode(...img.subarray(0, 4)) !== 'SAXB') return null;
  const dv = new DataView(img.buffer, img.byteOffset, img.byteLength);
  const n = dv.getUint16(8, true), ns = dv.getUint16(10, true);
  if (ns > MAX_SATS || n > MAX_PASSES || img.length < 400 + 36 * n) return null;
  return { t0: dv.getUint32(4, true), passes: n, sats: ns };
}
