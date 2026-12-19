// Assistente de instalação do UV-32 Hacked Edition (beta). Tudo no navegador: nada é enviado a servidor.
// Protocolo em wx-proto.js / wx-serial.js (GPL-3.0, a partir do tools/wx.py e do gravador do WaveX).
import { FLASH_SIZE, BASE, PIC_W, PIC_H, checkImage, patchCfg, studioImage, pictureBytes, checkBackup, cleanText, checkLang, LANG_BASE } from './wx-proto.js';
import { flash, WaveX } from './wx-serial.js';

const $ = id => document.getElementById(id);
// Textos no idioma da página (window.HX_T, de strings.json). Mensagens que o protocolo devolve em português passam
// por traduz(), sem mexer em wx-proto.js/wx-serial.js. Endereços a partir da raiz do site (este arquivo fica em js/).
const HX = window.HX_T || {};
const T = (k, ...a) => String(HX[k] != null ? HX[k] : k).replace(/\{(\d)\}/g, (_, i) => a[+i]);
const ERROS = (HX._erros || []).map(([re, por]) => [new RegExp(re, 'g'), por]);
const traduz = t => ERROS.reduce((s, [re, por]) => s.replace(re, por), String(t));
const SITE = new URL('../', import.meta.url).href;
const st = { backupOk: false, manifesto: null, parar: false, ocupado: false, studio: null, imgPadrao: null };

function msg(id, texto, tipo = '') { const e = $(id); e.textContent = traduz(texto); e.className = 'msg' + (tipo ? ' ' + tipo : ''); }
function log(t) { const e = $('log'); e.textContent += new Date().toISOString().slice(11, 19) + '  ' + traduz(t) + '\n'; e.scrollTop = e.scrollHeight; }
function prog(id, feito, total) { const p = $(id); p.hidden = false; p.max = total || 1; p.value = feito; }

async function sha256(buf) {
  const h = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(h), b => b.toString(16).padStart(2, '0')).join('');
}
function baixa(nome, dados, tipo = 'application/octet-stream') {
  const url = URL.createObjectURL(new Blob([dados], { type: tipo }));
  const a = Object.assign(document.createElement('a'), { href: url, download: nome });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
const lerArquivo = f => f.arrayBuffer().then(b => new Uint8Array(b));

async function porta() {
  if (!('serial' in navigator)) throw new Error(T('uv32.no_serial'));
  return navigator.serial.requestPort();
}

function libera() {
  const pronto = st.backupOk || $('c-fabrica').checked;
  $('fs-instalar').disabled = !pronto || st.ocupado;
  $('passo-instalar').dataset.estado = pronto ? 'aberto' : 'bloqueado';
  $('passo-backup').dataset.estado = st.backupOk ? 'feito' : 'aberto';
  const ok = $('c-modelo').checked && $('c-volta').checked && !!arquivoDaVersao() && !st.ocupado;
  $('b-gravar').disabled = !ok;
  $('b-backup').disabled = st.ocupado;
  $('b-personalizar').disabled = st.ocupado;
  const voz = arquivoDaVersao('voz');
  $('b-voz').disabled = st.ocupado || !voz;
  $('a-voz').hidden = !voz;
  if (voz) $('a-voz').href = `${SITE}firmware/${encodeURIComponent(voz.v.tag)}/${encodeURIComponent(voz.f.name)}`;
  const lng = arquivoDaVersao('lang');
  $('b-idioma').disabled = st.ocupado || !lng;
  $('a-idioma').hidden = !lng;
  if (lng) $('a-idioma').href = `${SITE}firmware/${encodeURIComponent(lng.v.tag)}/${encodeURIComponent(lng.f.name)}`;
}

/* ------------------------------------------------------------------ 1. backup */
let ultimoBackup = null;
$('b-backup').addEventListener('click', async () => {
  st.parar = false; st.ocupado = true; libera();
  $('b-backup-parar').hidden = false;
  let wx = null;
  try {
    const p = await porta();
    msg('m-backup', T('inst.talking'));
    wx = await new WaveX(p, log).open(() => st.parar);
    log(T('uv32.log_radio', wx.ver, wx.chip.toString(16)));
    msg('m-backup', T('uv32.answered', wx.ver));
    const t0 = performance.now();
    const dados = await wx.read(0, FLASH_SIZE, (a, n) => {
      prog('p-backup', a, n);
      if ((a & 0xFFFF) === 0) msg('m-backup', T('uv32.progress', a >> 10, n >> 10, (a / 1024 / ((performance.now() - t0) / 1000)).toFixed(1)));
    }, () => st.parar);
    const erro = checkBackup(dados);
    if (erro) throw new Error(T('uv32.bad_read', erro));
    ultimoBackup = await sha256(dados);
    const nome = `uv32-backup-${new Date().toISOString().slice(0, 10)}.bin`;
    baixa(nome, dados);
    msg('m-backup', T('uv32.saved', nome), 'bom');
  } catch (e) {
    msg('m-backup', T('inst.failed', traduz(e.message || e)), 'ruim'); log('backup: ' + (e.message || e));
  } finally {
    if (wx) await wx.close();
    st.ocupado = false; $('b-backup-parar').hidden = true; libera();
  }
});
$('b-backup-parar').addEventListener('click', () => { st.parar = true; });

$('f-confere').addEventListener('change', async ev => {
  const f = ev.target.files[0];
  if (!f) return;
  const dados = await lerArquivo(f);
  const erro = checkBackup(dados);
  if (erro) { st.backupOk = false; msg('m-confere', T('uv32.not_full', erro), 'ruim'); libera(); return; }
  const s = await sha256(dados);
  if (ultimoBackup && s !== ultimoBackup) { st.backupOk = false; msg('m-confere', T('uv32.differs'), 'ruim'); libera(); return; }
  st.backupOk = true;
  msg('m-confere', T('uv32.backup_ok', (dados.length / 1048576).toFixed(0), s.slice(0, 12)), 'bom');
  libera();
});
$('c-fabrica').addEventListener('change', libera);

/* ------------------------------------------------------------------ 2. gravar */
async function carregaVersoes() {
  const s = $('s-versao');
  try {
    const r = await fetch(SITE + 'firmware/index.json', { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    st.manifesto = await r.json();
    const rel = (st.manifesto.releases || []).filter(v => v.files.some(f => f.kind === 'bin'));
    st.manifesto.releases = rel;
    if (!rel.length) throw new Error('vazio');
    s.innerHTML = rel.map((v, i) => `<option value="${i}">${v.name}${v.prerelease ? T('inst.testing') : ''}${i === 0 ? T('inst.newest') : ''}</option>`).join('');
    await carregaStudio();
  } catch {
    s.innerHTML = `<option value="">${T('inst.no_release')}</option>`;
  }
  libera();
}
function versao() { return st.manifesto && st.manifesto.releases[+$('s-versao').value]; }
function arquivoDaVersao(kind = 'bin') { const v = versao(); const f = v && v.files.find(x => x.kind === kind); return f ? { v, f } : null; }
async function baixaDaVersao(kind) {
  const a = arquivoDaVersao(kind);
  if (!a) return null;
  const r = await fetch(`${SITE}firmware/${encodeURIComponent(a.v.tag)}/${encodeURIComponent(a.f.name)}`);
  if (!r.ok) throw new Error(T('uv32.dl_fail', a.f.name, r.status));
  const dados = new Uint8Array(await r.arrayBuffer());
  if (await sha256(dados) !== a.f.sha256) throw new Error(T('uv32.sha_diff', a.f.name));
  return dados;
}
$('s-versao').addEventListener('change', async () => { await carregaStudio(); libera(); });
for (const id of ['c-modelo', 'c-volta']) $(id).addEventListener('change', libera);

$('b-gravar').addEventListener('click', async () => {
  st.parar = false; st.ocupado = true; libera();
  $('b-gravar-parar').hidden = false;
  try {
    msg('m-gravar', T('uv32.dl_fw'));
    let img = await baixaDaVersao('bin');
    const erro = checkImage(img);
    if (erro) throw new Error(erro);
    img = patchCfg(img, { listenOnly: $('c-escuta').checked });
    log(T('uv32.log_fw', img.length) + ($('c-escuta').checked ? T('uv32.log_rx_only') : ''));
    const p = await porta();
    const r = await flash(p, img, {
      say: t => msg('m-gravar', t), ask: t => msg('m-gravar', t), log,
      progress: (a, n) => prog('p-gravar', a, n), cancelled: () => st.parar,
    });
    msg('m-gravar', r.running
      ? T('uv32.running')
      : T('uv32.no_ready'), r.running ? 'bom' : '');
    if (r.running) $('passo-instalar').dataset.estado = 'feito';
    // o idioma vai junto (marcado de fábrica): o rádio acabou de ligar, dá um tempo para ele chegar à tela inicial
    if (r.running && $('c-idioma').checked && arquivoDaVersao('lang')) { st.idiomaDepois = true; }
  } catch (e) {
    msg('m-gravar', T('uv32.flash_fail', traduz(e.message || e)), 'ruim');
    log('gravar: ' + (e.message || e));
  } finally {
    st.ocupado = false; $('b-gravar-parar').hidden = true; libera();
    if (st.idiomaDepois) {
      st.idiomaDepois = false;
      msg('m-idioma', T('uv32.lang_soon'));
      setTimeout(() => mandaIdioma(), 4000);
    }
  }
});
$('b-gravar-parar').addEventListener('click', () => { st.parar = true; });

/* ------------------------------------------------------------------ 3. personalizar */
async function carregaStudio() {
  try {
    const dados = await baixaDaVersao('studio');
    st.studio = dados ? JSON.parse(new TextDecoder().decode(dados)) : null;
  } catch (e) { st.studio = null; log('studio.json: ' + e.message); }
  if (st.studio && !$('t-linha2').value) $('t-linha2').value = st.studio.line2 || '';
  try {
    const dados = await baixaDaVersao('picture');
    if (dados) { st.imgPadrao = await createImageBitmap(new Blob([dados], { type: 'image/png' })); desenha(st.imgPadrao); }
  } catch (e) { log('boot.png: ' + e.message); }
}
function desenha(bmp) {
  const cv = $('cv-imagem'), cx = cv.getContext('2d');
  cx.fillStyle = '#000'; cx.fillRect(0, 0, PIC_W, PIC_H);
  const k = Math.max(PIC_W / bmp.width, PIC_H / bmp.height);   // preenche a tela, corta o que sobra
  const w = bmp.width * k, h = bmp.height * k;
  cx.drawImage(bmp, (PIC_W - w) / 2, (PIC_H - h) / 2, w, h);
}
$('f-imagem').addEventListener('change', async ev => {
  const f = ev.target.files[0];
  if (f) desenha(await createImageBitmap(f)); else if (st.imgPadrao) desenha(st.imgPadrao);
});
$('t-call').addEventListener('input', ev => { const v = cleanText(ev.target.value, 11); if (v !== ev.target.value) ev.target.value = v; });

$('b-personalizar').addEventListener('click', async () => {
  if (!st.studio) { msg('m-personalizar', T('uv32.no_studio'), 'ruim'); return; }
  const call = cleanText($('t-call').value, 11), linha2 = cleanText($('t-linha2').value, 23);
  const comImagem = $('c-imagem').checked;
  // sem imagem nova, o Studio não pede imagem (a área pode estar vazia num rádio que nunca recebeu uma)
  const s = Object.assign({}, st.studio, { call, line2: linha2, picture: comImagem });
  const bloco = studioImage(s);
  st.ocupado = true; libera();
  let wx = null;
  try {
    const p = await porta();
    msg('m-personalizar', T('inst.talking'));
    wx = await new WaveX(p, log).open();
    msg('m-personalizar', T('uv32.w_studio'));
    await wx.writeBlock(BASE.STU, bloco, (a, n) => prog('p-personalizar', a, n));
    const volta = await wx.read(BASE.STU, bloco.length);
    if (volta.some((b, i) => b !== bloco[i])) throw new Error(T('uv32.studio_diff'));
    log(T('uv32.log_studio') + (call ? ` (${call})` : T('uv32.no_call')));
    if (comImagem) {
      msg('m-personalizar', T('uv32.w_pic'));
      const px = $('cv-imagem').getContext('2d').getImageData(0, 0, PIC_W, PIC_H).data;
      const dados = pictureBytes(px);
      await wx.writeRaw(BASE.PIC, dados, (a, n) => prog('p-personalizar', a, n));
      const ini = await wx.read(BASE.PIC, 4096);
      if (ini.some((b, i) => b !== dados[i])) throw new Error(T('uv32.pic_diff'));
      log(T('uv32.log_pic'));
    }
    await wx.theme(5);
    msg('m-personalizar', T('uv32.studio_done'), 'bom');
  } catch (e) {
    msg('m-personalizar', T('inst.failed', traduz(e.message || e)), 'ruim'); log('personalizar: ' + (e.message || e));
  } finally {
    if (wx) await wx.close();
    st.ocupado = false; libera();
  }
});

/* ------------------------------------------------------------------ 3b. voz em português (opcional) */
const VOZ_BASE = 0x1B8000, VOZ_FIM = 0x1F0000;   // o mesmo do wx.py voice
$('b-voz').addEventListener('click', async () => {
  st.ocupado = true; libera();
  let wx = null;
  try {
    const img = await baixaDaVersao('voz');
    if (!img) throw new Error(T('uv32.no_voice'));
    if (String.fromCharCode(...img.subarray(0, 4)) !== 'UVV1' || VOZ_BASE + img.length > VOZ_FIM) throw new Error(T('uv32.not_voice'));
    const palavras = new DataView(img.buffer, img.byteOffset).getUint32(4, true);
    log(T('uv32.log_voice', palavras, img.length));
    const p = await porta();
    msg('m-voz', T('inst.talking'));
    wx = await new WaveX(p, log).open();
    msg('m-voz', T('uv32.w_voice'));
    await wx.writeBlock(VOZ_BASE, img, (a, n) => prog('p-voz', a, n));
    const volta = await wx.read(VOZ_BASE, img.length);
    if (volta.some((b, i) => b !== img[i])) throw new Error(T('uv32.voice_diff'));
    log(T('uv32.log_voice_ok'));
    msg('m-voz', T('uv32.voice_done'), 'bom');
  } catch (e) {
    msg('m-voz', T('inst.failed', traduz(e.message || e)), 'ruim'); log('voz: ' + (e.message || e));
  } finally {
    if (wx) await wx.close();
    st.ocupado = false; libera();
  }
});

/* ------------------------------------------------------------------ 2b. idioma das telas (hx2 em diante) */
// O mesmo do wx.py lang: o pacote confere (checkLang), vai para 0x1F9000 e é lido de volta.
async function mandaIdioma() {
  if (st.ocupado) return;
  st.ocupado = true; libera();
  let wx = null;
  try {
    const img = await baixaDaVersao('lang');
    if (!img) throw new Error(T('uv32.no_lang'));
    if (checkLang(img)) throw new Error(T('uv32.not_lang'));
    log(T('uv32.log_lang', new DataView(img.buffer, img.byteOffset).getUint16(4, true), img.length));
    const p = await porta();
    msg('m-idioma', T('inst.talking'));
    wx = await new WaveX(p, log).open();
    msg('m-idioma', T('uv32.w_lang'));
    await wx.writeBlock(LANG_BASE, img, (a, n) => prog('p-idioma', a, n));
    const volta = await wx.read(LANG_BASE, img.length);
    if (volta.some((b, i) => b !== img[i])) throw new Error(T('uv32.lang_diff'));
    log(T('uv32.log_lang_ok'));
    msg('m-idioma', T('uv32.lang_done'), 'bom');
    $('passo-idioma').dataset.estado = 'feito';
  } catch (e) {
    msg('m-idioma', T('inst.failed', traduz(e.message || e)), 'ruim'); log('idioma: ' + (e.message || e));
  } finally {
    if (wx) await wx.close();
    st.ocupado = false; libera();
  }
}
$('b-idioma').addEventListener('click', mandaIdioma);

if (!('serial' in navigator)) $('sem-serial').hidden = false;
carregaVersoes();
libera();
