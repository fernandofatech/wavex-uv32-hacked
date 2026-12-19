// Página "Repetidoras do Brasil": lê dados/repetidoras-br.json (gerado por site/tools/repetidoras.py a partir dos
// dados abertos da Anatel), filtra por estado, faixa e texto, baixa o CSV do CHIRP do que está filtrado e manda as
// escolhidas para o editor de canais. O mesmo arquivo nos dois sites.
import { filterRepeaters, repeaterRow, rowsToChirp } from './canais-core.js';

const HX = window.HX_T || {};
const T = (k, ...a) => String(HX[k] != null ? HX[k] : k).replace(/\{(\d)\}/g, (_, i) => a[+i]);
const SITE = new URL('../', import.meta.url).href;
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const MAX_TABELA = 400;
let todas = [], filtradas = [];

function baixa(texto, nome) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([texto], { type: 'text/csv' }));
  a.download = nome; document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

function desenha() {
  filtradas = filterRepeaters(todas, { uf: $('r-uf').value, faixa: $('r-faixa').value, texto: $('r-busca').value });
  const linhas = filtradas.slice(0, MAX_TABELA).map(p => {
    const off = p.e ? (p.e - p.s) : 0;
    return `<tr><td>${esc(p.uf)}</td><td>${esc(p.m)}</td><td><code>${p.s.toFixed(3)}</code></td><td>${p.e ? (off > 0 ? '+' : '') + off.toFixed(3) : ''}</td><td>${p.f === '2m' ? '2 m' : '70 cm'}</td><td>${esc(p.i)}</td></tr>`;
  });
  $('r-linhas').innerHTML = linhas.join('') || `<tr><td colspan="6" class="ed-vazio">${T('rep.none')}</td></tr>`;
  $('r-conta').textContent = T('rep.count', filtradas.length, todas.length) +
    (filtradas.length > MAX_TABELA ? ' ' + T('rep.cut', MAX_TABELA) : '');
  $('r-csv').disabled = $('r-editor').disabled = !filtradas.length;
}

async function inicia() {
  try {
    const r = await fetch(SITE + 'dados/repetidoras-br.json');
    const d = await r.json();
    todas = d.repetidoras;
    if (d.data && $('r-data')) $('r-data').textContent = d.data;
  } catch (e) {
    $('r-conta').textContent = T('rep.fail');
    return;
  }
  const ufs = [...new Set(todas.map(p => p.uf))].sort();
  $('r-uf').insertAdjacentHTML('beforeend', ufs.map(u => `<option>${u}</option>`).join(''));
  for (const id of ['r-uf', 'r-faixa']) $(id).addEventListener('change', desenha);
  $('r-busca').addEventListener('input', desenha);
  $('r-csv').addEventListener('click', () => {
    const nome = ['repetidoras', $('r-uf').value, $('r-faixa').value].filter(Boolean).join('-').toLowerCase();
    baixa(rowsToChirp(filtradas.map((p, i) => repeaterRow(p, i + 1))), nome + '.csv');
  });
  $('r-editor').addEventListener('click', () => {
    if (filtradas.length > 200 && !confirm(T('rep.many', filtradas.length))) return;
    localStorage.setItem('hx-repetidoras', JSON.stringify({ lista: filtradas.slice(0, 999) }));
    location.href = 'canais.html';
  });
  desenha();
}

inicia();
