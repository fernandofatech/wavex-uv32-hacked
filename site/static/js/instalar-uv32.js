// Assistente de instalação do UV-32 Hacked Edition (beta). Tudo no navegador: nada é enviado a servidor.
// Protocolo em wx-proto.js / wx-serial.js (GPL-3.0, a partir do tools/wx.py e do gravador do WaveX).
import { FLASH_SIZE, BASE, PIC_W, PIC_H, checkImage, patchCfg, studioImage, pictureBytes, checkBackup, cleanText } from './wx-proto.js';
import { flash, WaveX } from './wx-serial.js';

const $ = id => document.getElementById(id);
const st = { backupOk: false, manifesto: null, parar: false, ocupado: false, studio: null, imgPadrao: null };

function msg(id, texto, tipo = '') { const e = $(id); e.textContent = texto; e.className = 'msg' + (tipo ? ' ' + tipo : ''); }
function log(t) { const e = $('log'); e.textContent += new Date().toISOString().slice(11, 19) + '  ' + t + '\n'; e.scrollTop = e.scrollHeight; }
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
  if (!('serial' in navigator)) throw new Error('este navegador não tem Web Serial: use Chrome ou Edge num computador');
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
  if (voz) $('a-voz').href = `firmware/${encodeURIComponent(voz.v.tag)}/${encodeURIComponent(voz.f.name)}`;
}

/* ------------------------------------------------------------------ 1. backup */
let ultimoBackup = null;
$('b-backup').addEventListener('click', async () => {
  st.parar = false; st.ocupado = true; libera();
  $('b-backup-parar').hidden = false;
  let wx = null;
  try {
    const p = await porta();
    msg('m-backup', 'Falando com o rádio...');
    wx = await new WaveX(p, log).open(() => st.parar);
    log(`rádio: WaveX ${wx.ver}, chip ${wx.chip.toString(16)}`);
    msg('m-backup', `WaveX ${wx.ver} respondeu. Copiando 2 MB...`);
    const t0 = performance.now();
    const dados = await wx.read(0, FLASH_SIZE, (a, n) => {
      prog('p-backup', a, n);
      if ((a & 0xFFFF) === 0) msg('m-backup', `${a >> 10} de ${n >> 10} KB, ${(a / 1024 / ((performance.now() - t0) / 1000)).toFixed(1)} KB/s`);
    }, () => st.parar);
    const erro = checkBackup(dados);
    if (erro) throw new Error('o backup lido não parece certo: ' + erro);
    ultimoBackup = await sha256(dados);
    const nome = `uv32-backup-${new Date().toISOString().slice(0, 10)}.bin`;
    baixa(nome, dados);
    msg('m-backup', `Backup baixado como ${nome}. Agora escolha esse arquivo abaixo para conferir.`, 'bom');
  } catch (e) {
    msg('m-backup', 'Não deu: ' + (e.message || e), 'ruim'); log('backup: ' + (e.message || e));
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
  if (erro) { st.backupOk = false; msg('m-confere', 'Este arquivo não é um backup completo: ' + erro, 'ruim'); libera(); return; }
  const s = await sha256(dados);
  if (ultimoBackup && s !== ultimoBackup) { st.backupOk = false; msg('m-confere', 'O arquivo é diferente do que acabou de ser lido do rádio.', 'ruim'); libera(); return; }
  st.backupOk = true;
  msg('m-confere', `Backup conferido (${(dados.length / 1048576).toFixed(0)} MB, SHA-256 ${s.slice(0, 12)}...). Guarde esse arquivo.`, 'bom');
  libera();
});
$('c-fabrica').addEventListener('change', libera);

/* ------------------------------------------------------------------ 2. gravar */
async function carregaVersoes() {
  const s = $('s-versao');
  try {
    const r = await fetch('firmware/index.json', { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    st.manifesto = await r.json();
    const rel = (st.manifesto.releases || []).filter(v => v.files.some(f => f.kind === 'bin'));
    st.manifesto.releases = rel;
    if (!rel.length) throw new Error('vazio');
    s.innerHTML = rel.map((v, i) => `<option value="${i}">${v.name}${v.prerelease ? ' (em teste)' : ''}${i === 0 ? ' · a mais nova' : ''}</option>`).join('');
    await carregaStudio();
  } catch {
    s.innerHTML = '<option value="">Ainda não há versão publicada para gravar pelo navegador</option>';
  }
  libera();
}
function versao() { return st.manifesto && st.manifesto.releases[+$('s-versao').value]; }
function arquivoDaVersao(kind = 'bin') { const v = versao(); const f = v && v.files.find(x => x.kind === kind); return f ? { v, f } : null; }
async function baixaDaVersao(kind) {
  const a = arquivoDaVersao(kind);
  if (!a) return null;
  const r = await fetch(`firmware/${encodeURIComponent(a.v.tag)}/${encodeURIComponent(a.f.name)}`);
  if (!r.ok) throw new Error(`não deu para baixar ${a.f.name} (${r.status})`);
  const dados = new Uint8Array(await r.arrayBuffer());
  if (await sha256(dados) !== a.f.sha256) throw new Error(`${a.f.name} chegou diferente do publicado (SHA-256)`);
  return dados;
}
$('s-versao').addEventListener('change', async () => { await carregaStudio(); libera(); });
for (const id of ['c-modelo', 'c-volta']) $(id).addEventListener('change', libera);

$('b-gravar').addEventListener('click', async () => {
  st.parar = false; st.ocupado = true; libera();
  $('b-gravar-parar').hidden = false;
  try {
    msg('m-gravar', 'Baixando o firmware...');
    let img = await baixaDaVersao('bin');
    const erro = checkImage(img);
    if (erro) throw new Error(erro);
    img = patchCfg(img, { listenOnly: $('c-escuta').checked });
    log(`firmware ${img.length} bytes${$('c-escuta').checked ? ', só recepção' : ''}`);
    const p = await porta();
    const r = await flash(p, img, {
      say: t => msg('m-gravar', t), ask: t => msg('m-gravar', t), log,
      progress: (a, n) => prog('p-gravar', a, n), cancelled: () => st.parar,
    });
    msg('m-gravar', r.running
      ? 'Gravado e rodando. Tire o cabo para ouvir o rádio. Depois, se quiser, siga para o passo 3.'
      : 'Gravado. O rádio não mandou a linha de pronto: confira a tela. Se travou, desligue, ligue e grave de novo.', r.running ? 'bom' : '');
    if (r.running) $('passo-instalar').dataset.estado = 'feito';
  } catch (e) {
    msg('m-gravar', 'Não deu: ' + (e.message || e) + '. O carregador do rádio nunca é apagado: dá para tentar de novo.', 'ruim');
    log('gravar: ' + (e.message || e));
  } finally {
    st.ocupado = false; $('b-gravar-parar').hidden = true; libera();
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
  if (!st.studio) { msg('m-personalizar', 'O studio.json da versão não carregou. Recarregue a página.', 'ruim'); return; }
  const call = cleanText($('t-call').value, 11), linha2 = cleanText($('t-linha2').value, 23);
  const comImagem = $('c-imagem').checked;
  // sem imagem nova, o Studio não pede imagem (a área pode estar vazia num rádio que nunca recebeu uma)
  const s = Object.assign({}, st.studio, { call, line2: linha2, picture: comImagem });
  const bloco = studioImage(s);
  st.ocupado = true; libera();
  let wx = null;
  try {
    const p = await porta();
    msg('m-personalizar', 'Falando com o rádio...');
    wx = await new WaveX(p, log).open();
    msg('m-personalizar', 'Gravando o Studio...');
    await wx.writeBlock(BASE.STU, bloco, (a, n) => prog('p-personalizar', a, n));
    const volta = await wx.read(BASE.STU, bloco.length);
    if (volta.some((b, i) => b !== bloco[i])) throw new Error('o Studio lido de volta é diferente do gravado');
    log('Studio conferido' + (call ? ` (${call})` : ' (sem indicativo)'));
    if (comImagem) {
      msg('m-personalizar', 'Gravando a imagem de abertura...');
      const px = $('cv-imagem').getContext('2d').getImageData(0, 0, PIC_W, PIC_H).data;
      const dados = pictureBytes(px);
      await wx.writeRaw(BASE.PIC, dados, (a, n) => prog('p-personalizar', a, n));
      const ini = await wx.read(BASE.PIC, 4096);
      if (ini.some((b, i) => b !== dados[i])) throw new Error('o começo da imagem lido de volta é diferente');
      log('imagem conferida');
    }
    await wx.theme(5);
    msg('m-personalizar', 'Pronto. Desligue e ligue o rádio para ver a abertura nova.', 'bom');
  } catch (e) {
    msg('m-personalizar', 'Não deu: ' + (e.message || e), 'ruim'); log('personalizar: ' + (e.message || e));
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
    if (!img) throw new Error('esta versão não tem pacote de voz');
    if (String.fromCharCode(...img.subarray(0, 4)) !== 'UVV1' || VOZ_BASE + img.length > VOZ_FIM) throw new Error('o arquivo não é um pacote de voz para este rádio');
    const palavras = new DataView(img.buffer, img.byteOffset).getUint32(4, true);
    log(`voz: ${palavras} palavras, ${img.length} bytes`);
    const p = await porta();
    msg('m-voz', 'Falando com o rádio...');
    wx = await new WaveX(p, log).open();
    msg('m-voz', 'Gravando a voz...');
    await wx.writeBlock(VOZ_BASE, img, (a, n) => prog('p-voz', a, n));
    const volta = await wx.read(VOZ_BASE, img.length);
    if (volta.some((b, i) => b !== img[i])) throw new Error('a voz lida de volta é diferente da gravada');
    log('voz conferida');
    msg('m-voz', 'Pronto. Ligue a voz em OK › Settings › Speak.', 'bom');
  } catch (e) {
    msg('m-voz', 'Não deu: ' + (e.message || e), 'ruim'); log('voz: ' + (e.message || e));
  } finally {
    if (wx) await wx.close();
    st.ocupado = false; libera();
  }
});

if (!('serial' in navigator)) $('sem-serial').hidden = false;
carregaVersoes();
libera();
