// Tema, menu no celular, busca local (busca.json) e a página de vídeos (videos.json). Sem bibliotecas.
(function () {
  'use strict';
  var doc = document.documentElement;

  // tema claro / escuro (o escolhido fica no navegador)
  var tb = document.querySelector('.tema-btn');
  if (tb) tb.addEventListener('click', function () {
    var t = doc.dataset.tema === 'claro' ? 'escuro' : 'claro';
    doc.dataset.tema = t;
    try { localStorage.setItem('tema', t); } catch (e) { /* sem armazenamento */ }
  });

  // menu principal e lista do manual no celular
  function alterna(btn, alvo) {
    if (!btn || !alvo) return;
    btn.addEventListener('click', function () {
      var a = alvo.classList.toggle('aberto');
      btn.setAttribute('aria-expanded', a ? 'true' : 'false');
    });
  }
  alterna(document.querySelector('.menu-btn'), document.getElementById('menu-principal'));
  alterna(document.querySelector('.lateral-btn'), document.querySelector('.lateral-lista'));

  // busca
  var raiz = (document.querySelector('.busca-btn') || {}).dataset ? document.querySelector('.busca-btn').dataset.raiz : './';
  var caixa = document.querySelector('.busca'), campo = caixa && caixa.querySelector('input'),
    lista = caixa && caixa.querySelector('.busca-res'), indice = null, sel = 0;
  function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function abre() {
    caixa.hidden = false; campo.value = ''; lista.innerHTML = ''; campo.focus();
    if (!indice) fetch(raiz + 'busca.json').then(function (r) { return r.json(); }).then(function (j) {
      indice = j.map(function (p) { return { p: p, t: norm(p.t), h: norm(p.h.join(' ')), x: norm(p.x) }; });
    }).catch(function () { lista.innerHTML = '<li>Não deu para carregar o índice da busca.</li>'; });
  }
  function fecha() { caixa.hidden = true; }
  function trecho(p, termos) {
    var x = p.x, nx = norm(x), i = nx.indexOf(termos[0]);
    if (i < 0) return x.slice(0, 120);
    var a = Math.max(0, i - 50), s = (a ? '…' : '') + x.slice(a, i + 90) + '…';
    return s;
  }
  function busca() {
    var q = norm(campo.value.trim());
    if (!indice || !q) { lista.innerHTML = ''; return; }
    var termos = q.split(/\s+/).filter(Boolean);
    var res = [];
    indice.forEach(function (e) {
      var pts = 0;
      for (var k = 0; k < termos.length; k++) {
        var t = termos[k], v = 0;
        if (e.t.indexOf(t) >= 0) v += 10;
        if (e.h.indexOf(t) >= 0) v += 5;
        if (e.x.indexOf(t) >= 0) v += 1 + Math.min(4, e.x.split(t).length - 2);
        if (!v) return;
        pts += v;
      }
      res.push([pts, e]);
    });
    res.sort(function (a, b) { return b[0] - a[0]; });
    sel = 0;
    lista.innerHTML = res.slice(0, 12).map(function (r, i) {
      var p = r[1].p, tx = esc(trecho(p, termos));
      termos.forEach(function (t) { if (t.length > 1) tx = tx.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); });
      return '<li><a href="' + raiz + p.u + '"' + (i ? '' : ' class="sel"') + '>' + esc(p.t) + (p.g ? ' <small style="display:inline">· ' + esc(p.g) + '</small>' : '') + '<small>' + tx + '</small></a></li>';
    }).join('') || '<li class="pequeno" style="padding:8px 12px">Nada encontrado. Tente outra palavra (por exemplo: varredura, VOX, backup).</li>';
  }
  if (caixa) {
    document.querySelector('.busca-btn').addEventListener('click', abre);
    caixa.addEventListener('click', function (e) { if (e.target === caixa) fecha(); });
    campo.addEventListener('input', busca);
    document.addEventListener('keydown', function (e) {
      if ((e.key === '/' || (e.key === 'k' && (e.ctrlKey || e.metaKey))) && caixa.hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); abre(); return; }
      if (caixa.hidden) return;
      var as = lista.querySelectorAll('a');
      if (e.key === 'Escape') fecha();
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!as.length) return;
        as[sel] && as[sel].classList.remove('sel');
        sel = (sel + (e.key === 'ArrowDown' ? 1 : as.length - 1)) % as.length;
        as[sel].classList.add('sel'); as[sel].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter' && as[sel]) { location.href = as[sel].href; }
    });
  }

  // vídeos: videos.json; um vídeo cujo arquivo ainda não chegou fica escondido
  var vw = document.getElementById('lista-videos');
  if (vw) {
    fetch(vw.dataset.manifesto || 'videos.json').then(function (r) { return r.json(); }).then(function (m) {
      var base = m.base || 'media/videos/';
      return Promise.all(m.videos.map(function (v) {
        return fetch(base + v.mp4, { method: 'HEAD' }).then(function (r) { return r.ok ? v : null; }).catch(function () { return null; });
      })).then(function (vs) {
        vs = vs.filter(Boolean);
        var vazio = document.getElementById('sem-videos');
        if (!vs.length) { if (vazio) vazio.hidden = false; return; }
        vw.innerHTML = vs.map(function (v, i) {
          var caps = (v.capitulos || []).map(function (c) {
            return '<li><button data-v="' + i + '" data-t="' + c.t + '">' + esc(c.tempo || '') + '</button> ' + esc(c.titulo) + '</li>';
          }).join('');
          return '<article class="cartao video" id="' + esc(v.id) + '"><h3>' + esc(v.titulo) + '</h3>' +
            '<video id="v' + i + '" controls preload="none"' + (v.vertical ? ' class="vertical"' : '') +
            (v.poster ? ' poster="' + base + esc(v.poster) + '"' : '') + '>' +
            '<source src="' + base + esc(v.mp4) + '" type="video/mp4">' +
            (v.vtt ? '<track kind="subtitles" srclang="pt-BR" label="Português" src="' + base + esc(v.vtt) + '" default>' : '') +
            '</video><p>' + esc(v.descricao || '') + '</p>' +
            (caps ? '<details><summary>Capítulos</summary><ol class="caps">' + caps + '</ol></details>' : '') + '</article>';
        }).join('');
        vw.addEventListener('click', function (e) {
          var b = e.target.closest('button[data-t]');
          if (!b) return;
          var el = document.getElementById('v' + b.dataset.v);
          el.currentTime = +b.dataset.t; el.play();
        });
      });
    }).catch(function () { var vazio = document.getElementById('sem-videos'); if (vazio) vazio.hidden = false; });
  }
})();
