// Satélites no rádio: a página faz o que `tools/wx.py sat` faz, sem terminal. Pega a posição (localizador, lat/lon ou
// o GPS do aparelho), os TLEs (CelesTrak direto, com o dados/tle.json do site de reserva), calcula as passagens aqui
// mesmo (sat-core.js) e grava a imagem SAXB pelo cabo (wx-serial.js), só na área de satélites (0x1A8000), lendo de
// volta para conferir. A posição não sai do navegador.
import { WaveX } from './wx-serial.js';
import { baixa, T } from './canais-ui.js';
import * as sat from './sat-core.js';

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const LANG = (window.HX_T && window.HX_T._lang) || 'pt';
const ERROS = (window.HX_T && window.HX_T._erros || []).map(([re, por]) => [new RegExp(re, 'g'), por]);
const traduz = t => ERROS.reduce((s, [re, por]) => s.replace(re, por), String(t && t.message || t));
const DADOS = new URL('../dados/', import.meta.url);
const CELESTRAK = 'https://celestrak.org/NORAD/elements/gp.php?GROUP=amateur&FORMAT=tle';
const CACHE = 'hx-sat-tle', POS = 'hx-sat-pos', ESCOLHA = 'hx-sat-escolha';
const MODOS = ['', 'FM', 'NFM', 'AM', 'USB'];

const st = { cat: [], tles: null, fonte: '', quando: null, pos: null, calc: null };

function msg(id, t, tipo = '') { const e = $(id); e.textContent = t; e.className = 'msg' + (tipo ? ' ' + tipo : ''); }
const ler = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } };
const guarda = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* modo anônimo */ } };
const quando = ms => new Intl.DateTimeFormat(document.documentElement.lang || LANG,
  { weekday: 'short', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).format(new Date(ms));
const dataHora = ms => new Intl.DateTimeFormat(document.documentElement.lang || LANG, { dateStyle: 'short', timeStyle: 'short' }).format(new Date(ms));
const num = v => { const n = parseFloat(String(v).replace(',', '.')); return Number.isFinite(n) ? n : NaN; };
const RUMOS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
const rumo = az => RUMOS[Math.round(az / 45) % 8];

// ------------------------------------------------------------------------------------------------ posição
function mostraPos() {
  const p = st.pos;
  $('sat-pos-ok').textContent = p ? T('sat.pos_is', p.lat.toFixed(4), p.lon.toFixed(4), sat.toLocator(p.lat, p.lon)) : '';
  atualiza();
}

function posDoForm() {
  const loc = $('sat-loc').value.trim(), lat = num($('sat-lat').value), lon = num($('sat-lon').value);
  const alt = num($('sat-alt').value);
  if (loc && !$('sat-lat').value.trim()) {
    const [la, lo] = sat.locator(loc);
    return { lat: la, lon: lo, alt: Number.isFinite(alt) ? alt : 0, loc };
  }
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) throw new Error(T('sat.pos_bad'));
  return { lat, lon, alt: Number.isFinite(alt) ? alt : 0 };
}

function lePos() {
  try {
    st.pos = posDoForm();
    guarda(POS, { loc: $('sat-loc').value.trim(), lat: $('sat-lat').value.trim(), lon: $('sat-lon').value.trim(), alt: $('sat-alt').value.trim() });
    msg('sat-pos-msg', '');
  } catch (e) {
    st.pos = null;
    if ($('sat-loc').value.trim() || $('sat-lat').value.trim()) msg('sat-pos-msg', T('sat.pos_bad'), 'ruim');
  }
  st.calc = null;
  mostraPos();
}

function gps() {
  if (!navigator.geolocation) { msg('sat-pos-msg', T('sat.gps_none'), 'ruim'); return; }
  msg('sat-pos-msg', T('sat.gps_wait'));
  navigator.geolocation.getCurrentPosition(p => {
    $('sat-loc').value = '';
    $('sat-lat').value = p.coords.latitude.toFixed(5);
    $('sat-lon').value = p.coords.longitude.toFixed(5);
    if (p.coords.altitude != null) $('sat-alt').value = Math.round(p.coords.altitude);
    lePos();
    msg('sat-pos-msg', T('sat.gps_ok'), 'bom');
  }, e => msg('sat-pos-msg', T('sat.gps_fail', e.message || e.code), 'ruim'), { enableHighAccuracy: false, timeout: 20000, maximumAge: 600000 });
}

// ------------------------------------------------------------------------------------------------ satélites
function linha(s, i) {
  const nota = s['nota_' + LANG] || s.nota || '';
  return `<tr data-i="${i}">
<td><input type="checkbox" data-c="on"${s.on ? ' checked' : ''} aria-label="${esc(T('sat.c_use'))}"></td>
<td><input class="curto" data-c="name" value="${esc(s.name)}" maxlength="7" aria-label="${esc(T('sat.c_name'))}"></td>
<td><input class="num" data-c="down" value="${s.down ? s.down.toFixed(3) : ''}" inputmode="decimal" aria-label="${esc(T('sat.c_down'))}"></td>
<td><input class="num" data-c="up" value="${s.up ? s.up.toFixed(3) : ''}" inputmode="decimal" placeholder="${esc(T('sat.rx_only'))}" aria-label="${esc(T('sat.c_up'))}"></td>
<td><input class="curto" data-c="tone" value="${s.tone ? s.tone.toFixed(1) : ''}" inputmode="decimal" placeholder="-" aria-label="${esc(T('sat.c_tone'))}"></td>
<td><select data-c="mode" aria-label="${esc(T('sat.c_mode'))}">${MODOS.map(m => `<option value="${m}"${m === (s.mode || '') ? ' selected' : ''}>${m || esc(T('sat.mode_def'))}</option>`).join('')}</select></td>
<td>${s.norad}</td>
<td><span class="ed-nota" style="color:var(--fraco)">${esc(nota)}${st.tles && !st.tles.has(s.norad) ? ' ' + esc(T('sat.no_tle')) : ''}</span></td></tr>`;
}

function desenha() {
  $('sat-linhas').innerHTML = st.cat.map(linha).join('');
  atualiza();
}

function marcados() { return st.cat.filter(s => s.on); }

function guardaEscolha() {
  guarda(ESCOLHA, st.cat.map(s => ({ k: s.chave, on: s.on, name: s.name, down: s.down, up: s.up, tone: s.tone, mode: s.mode })));
}

function mexe(ev) {
  const tr = ev.target.closest('tr[data-i]');
  if (!tr) return;
  const s = st.cat[+tr.dataset.i], c = ev.target.dataset.c, v = ev.target.value;
  if (c === 'on') {
    if (ev.target.checked && marcados().length >= sat.MAX_SATS) { ev.target.checked = false; msg('sat-msg-lista', T('sat.max16'), 'ruim'); return; }
    s.on = ev.target.checked;
  } else if (c === 'name') s.name = v.normalize('NFD').replace(/[^\x20-\x7E]/g, '').toUpperCase().slice(0, 7);
  else if (c === 'down') s.down = num(v);
  else if (c === 'up') s.up = v.trim() ? num(v) : 0;
  else if (c === 'tone') s.tone = v.trim() ? num(v) : 0;
  else if (c === 'mode') s.mode = v;
  if (c === 'name' && ev.type === 'change') ev.target.value = s.name;
  msg('sat-msg-lista', '');
  st.calc = null;
  guardaEscolha();
  atualiza();
}

function problemas() {
  const p = [];
  for (const s of marcados()) {
    if (!s.name) p.push(T('sat.e_name'));
    if (!Number.isFinite(s.down) || s.down < 18 || s.down > 1300) p.push(T('sat.e_down', s.name));
    if (s.up && (!Number.isFinite(s.up) || s.up < 18 || s.up > 1300)) p.push(T('sat.e_up', s.name));
    if (s.tone && !sat.toneNo(s.tone)) p.push(T('sat.e_tone', s.name));
  }
  return p;
}

// ------------------------------------------------------------------------------------------------ TLEs
async function carregaTles(forca = false) {
  msg('sat-tle', T('sat.tle_loading'));
  const mapa = new Map();
  let reserva = null, aoVivo = null;
  try {
    const r = await fetch(new URL('tle.json', DADOS), { cache: 'no-cache' });
    if (r.ok) reserva = await r.json();
  } catch (e) { /* sem reserva */ }
  if (reserva) for (const [k, v] of sat.readTles(reserva.tle)) mapa.set(k, v);
  const cache = ler(CACHE, null);
  if (!forca && cache && Date.now() - cache.t < 2 * 3600e3) aoVivo = cache;        // o CelesTrak pede no máximo 1 vez a cada 2 h
  else {
    try {
      const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 15000);
      const r = await fetch(CELESTRAK, { signal: ctl.signal });
      clearTimeout(tm);
      const txt = r.ok ? await r.text() : '';
      if (sat.readTles(txt).size >= 40) { aoVivo = { t: Date.now(), tle: txt }; guarda(CACHE, aoVivo); }
    } catch (e) { /* fica a reserva */ }
  }
  if (aoVivo) for (const [k, v] of sat.readTles(aoVivo.tle)) mapa.set(k, v);
  if (!mapa.size) { st.tles = null; msg('sat-tle', T('sat.tle_fail'), 'ruim'); atualiza(); return; }
  st.tles = mapa;
  if (aoVivo) { st.fonte = T('sat.src_live'); st.quando = aoVivo.t; }
  else { st.fonte = T('sat.src_site'); st.quando = Date.parse(reserva.atualizado); }
  const epocas = marcados().filter(s => mapa.has(s.norad)).map(s => sat.tleEpoch(mapa.get(s.norad)[0]));
  const velho = epocas.length ? Math.min(...epocas) : null;
  msg('sat-tle', T('sat.tle_ok', st.fonte, dataHora(st.quando)) + (velho ? ' ' + T('sat.tle_epoch', dataHora(velho)) : ''),
    velho && Date.now() - velho > 7 * 86400e3 ? 'ruim' : 'bom');
  st.calc = null;
  desenha();
}

// ------------------------------------------------------------------------------------------------ passagens
function calcula() {
  const dias = num($('sat-dias').value), minEl = num($('sat-minel').value);
  if (!(dias > 0 && dias <= 30)) throw new Error(T('sat.e_days'));
  if (!(minEl >= 0 && minEl < 90)) throw new Error(T('sat.e_minel'));
  const sats = marcados().filter(s => st.tles.has(s.norad)).map(s => ({
    name: s.name, down: s.down, up: s.up || 0, tone: s.tone || 0, mode: s.mode || '', norad: s.norad, tle: st.tles.get(s.norad),
  }));
  if (!sats.length) throw new Error(T('sat.e_none'));
  const t0 = Date.now() / 1000 - 600;                  // como o wx.py: começa dez minutos atrás
  const { img, passes } = sat.saxImage(sats, st.pos.lat, st.pos.lon, t0, dias, minEl, st.pos.alt || 0);
  st.calc = { img, passes, sats, t0, dias, minEl, quando: Date.now() };
  return st.calc;
}

function previa() {
  const c = st.calc;
  const agora = Date.now() / 1000;
  const prox = c.passes.filter(p => p.t + p.dur > agora).slice(0, 40);
  $('sat-passagens').innerHTML = prox.length ? prox.map(p => {
    const s = c.sats[p.sat], a = p.pts[0][0], b = p.pts[8][0];
    return `<tr><td>${esc(quando(p.t * 1000))}</td><td><b>${esc(s.name)}</b></td><td>${Math.round(p.max)}°</td>`
      + `<td>${Math.floor(p.dur / 60)}:${String(p.dur % 60).padStart(2, '0')}</td><td>${rumo(a)} → ${rumo(b)}</td>`
      + `<td>${s.down.toFixed(3)}${s.up ? ' / ' + s.up.toFixed(3) : ''}</td></tr>`;
  }).join('') : `<tr><td colspan="6" class="ed-vazio">${esc(T('sat.no_passes'))}</td></tr>`;
  const resto = c.passes.length - prox.length;
  $('sat-resumo').innerHTML = [T('sat.s_sats', c.sats.length), T('sat.s_passes', c.passes.length, c.dias), T('sat.s_bytes', c.img.length),
    resto > 0 ? T('sat.s_more', resto) : ''].filter(Boolean).map(x => `<span>${esc(x)}</span>`).join('');
}

function botaoCalcular() {
  try { lePos(); if (!st.pos) throw new Error(T('sat.pos_bad')); } catch (e) { msg('sat-msg-calc', traduz(e), 'ruim'); return; }
  const p = problemas();
  if (p.length) { msg('sat-msg-calc', p[0], 'ruim'); return; }
  msg('sat-msg-calc', T('sat.calculating'));
  setTimeout(() => {
    try {
      calcula();
      previa();
      msg('sat-msg-calc', T('sat.calc_ok', st.calc.passes.length), 'bom');
    } catch (e) { msg('sat-msg-calc', traduz(e), 'ruim'); }
    atualiza();
  }, 30);
}

// ------------------------------------------------------------------------------------------------ gravar e baixar
function pronto() {
  if (!st.calc) return false;
  if (Date.now() - st.calc.quando > 30 * 60e3) { calcula(); previa(); }   // calculado faz tempo: refaz a partir de agora
  return true;
}

async function grava() {
  if (!('serial' in navigator)) { msg('sat-msg-gravar', T('sat.no_serial'), 'ruim'); return; }
  if (!pronto()) return;
  const img = st.calc.img;
  if (img.length > sat.SAX_AREA || String.fromCharCode(...img.subarray(0, 4)) !== 'SAXB') { msg('sat-msg-gravar', 'SAXB?', 'ruim'); return; }
  let wx = null;
  $('sat-gravar').disabled = true;
  try {
    const porta = await navigator.serial.requestPort();
    msg('sat-msg-gravar', T('sat.connecting'));
    wx = await new WaveX(porta).open();
    const head = await wx.read(sat.SAX, 16);
    const tem = String.fromCharCode(...head.subarray(0, 4));
    if (tem !== 'SAXB' && !head.subarray(0, 4).every(b => b === 0xFF) && !confirm(T('sat.other'))) { msg('sat-msg-gravar', T('sat.cancelled')); return; }
    msg('sat-msg-gravar', T('sat.writing', st.calc.passes.length));
    await wx.writeBlock(sat.SAX, img, (a, n) => msg('sat-msg-gravar', T('sat.progress', Math.round(100 * a / n))), sat.SAX_AREA);
    msg('sat-msg-gravar', T('sat.checking'));
    const back = await wx.read(sat.SAX, img.length);
    if (!back.every((b, i) => b === img[i])) throw new Error(T('sat.differs'));
    msg('sat-msg-gravar', T('sat.written'), 'bom');
  } catch (e) {
    if (e && e.name === 'NotFoundError') msg('sat-msg-gravar', T('sat.no_port'));
    else msg('sat-msg-gravar', traduz(e), 'ruim');
  } finally {
    if (wx) await wx.close();
    atualiza();
  }
}

const carimbo = () => new Date().toISOString().slice(0, 10).replace(/-/g, '');

function baixaBin() {
  if (!pronto()) return;
  baixa(st.calc.img, `uv32-satelites-${carimbo()}.bin`, 'application/octet-stream');
}

function baixaWx() {
  if (!pronto()) return;
  const c = st.calc, p = st.pos;
  const cfg = {
    tle_files: ['satelites.tle'],
    ...(p.loc ? { locator: p.loc } : { lat: +p.lat.toFixed(5), lon: +p.lon.toFixed(5) }),
    alt_m: p.alt || 0,
    satellites: c.sats.map(s => ({ name: s.name, norad: s.norad, down: s.down, up: s.up, tone: s.tone, ...(s.mode ? { mode: s.mode } : {}) })),
  };
  const tle = c.sats.filter((s, i, a) => a.findIndex(x => x.norad === s.norad) === i).map(s => `${s.norad}\n${s.tle[0]}\n${s.tle[1]}\n`).join('');
  baixa(new TextEncoder().encode(JSON.stringify(cfg, null, 1) + '\n'), 'satelites.json', 'application/json');
  setTimeout(() => baixa(new TextEncoder().encode(tle), 'satelites.tle', 'text/plain'), 400);
}

function atualiza() {
  const n = marcados().length;
  $('sat-conta').textContent = T('sat.count', n, sat.MAX_SATS);
  $('sat-calcular').disabled = !(st.tles && n);
  const ok = !!st.calc;
  $('sat-bin').disabled = !ok;
  $('sat-wx').disabled = !ok;
  $('sat-gravar').disabled = !(ok && $('sat-ciente').checked && 'serial' in navigator);
}

// ------------------------------------------------------------------------------------------------ início
async function inicio() {
  try {
    const r = await fetch(new URL('satelites.json', DADOS));
    st.cat = (await r.json()).satelites.map((s, i) => ({ ...s, chave: s.name + '/' + s.norad + '/' + i, on: !!s.pre }));
  } catch (e) { msg('sat-msg-lista', T('sat.cat_fail'), 'ruim'); return; }
  const antes = ler(ESCOLHA, null);
  if (Array.isArray(antes)) {
    for (const s of st.cat) {
      const a = antes.find(x => x.k === s.chave);
      if (a) Object.assign(s, { on: a.on, name: a.name, down: a.down, up: a.up, tone: a.tone, mode: a.mode });
    }
  }
  const pos = ler(POS, null);
  if (pos) { $('sat-loc').value = pos.loc || ''; $('sat-lat').value = pos.lat || ''; $('sat-lon').value = pos.lon || ''; $('sat-alt').value = pos.alt || ''; }
  desenha();
  if (pos) lePos();
  if (!('serial' in navigator)) $('sat-sem-serial').hidden = false;
  for (const id of ['sat-loc', 'sat-lat', 'sat-lon', 'sat-alt']) $(id).addEventListener('change', lePos);
  $('sat-loc').addEventListener('input', () => { if ($('sat-loc').value.trim()) { $('sat-lat').value = ''; $('sat-lon').value = ''; } });
  $('sat-gps').addEventListener('click', gps);
  $('sat-esquecer').addEventListener('click', () => {
    for (const k of [POS, ESCOLHA, CACHE]) try { localStorage.removeItem(k); } catch (e) { /* */ }
    for (const id of ['sat-loc', 'sat-lat', 'sat-lon', 'sat-alt']) $(id).value = '';
    st.pos = null; st.calc = null; mostraPos();
    msg('sat-pos-msg', T('sat.forgot'), 'bom');
  });
  $('sat-linhas').addEventListener('change', mexe);
  $('sat-linhas').addEventListener('input', e => { if (e.target.dataset.c !== 'on' && e.target.dataset.c !== 'mode') mexe(e); });
  $('sat-tle-de-novo').addEventListener('click', () => carregaTles(true));
  $('sat-calcular').addEventListener('click', botaoCalcular);
  $('sat-dias').addEventListener('change', () => { st.calc = null; atualiza(); });
  $('sat-minel').addEventListener('change', () => { st.calc = null; atualiza(); });
  $('sat-ciente').addEventListener('change', atualiza);
  $('sat-gravar').addEventListener('click', grava);
  $('sat-bin').addEventListener('click', baixaBin);
  $('sat-wx').addEventListener('click', baixaWx);
  await carregaTles(false);
}

inicio();
