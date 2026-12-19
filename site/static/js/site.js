// Tema, menu, busca local (busca.json), vídeos (videos.json), assistente em passos e os efeitos leves
// (revelar ao rolar, inclinação do rádio, telas trocando, contadores). Sem bibliotecas. O mesmo arquivo nos dois sites.
// Todos os endereços são relativos (data-raiz), então o site funciona na raiz de um domínio ou numa subpasta.
// Idiomas: os textos vêm de window.HX_T (gerado pelo gen.py a partir de strings.json). data-raiz é a raiz do idioma
// (páginas, busca.json); data-site é a raiz do site (videos.json, media/).
(function () {
  'use strict';
  var doc = document.documentElement;
  var calmo = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function SVG(p, fill) {
    return '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" ' + (fill ? 'fill="currentColor"' : 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"') + '>' + p + '</svg>';
  }
  var I = {
    copiar: SVG('<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'),
    ok: SVG('<path d="M20 6 9 17l-5-5"/>'),
    cadeado: SVG('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    play: SVG('<path d="M8 5.1v13.8a1 1 0 0 0 1.5.9l10.6-6.9a1 1 0 0 0 0-1.7L9.5 4.2A1 1 0 0 0 8 5.1z"/>', true)
  };
  var bb = $('.busca-btn');
  var raiz = (bb && bb.dataset.raiz) || './';
  var site = (bb && bb.dataset.site) || raiz;
  var HX = window.HX_T || {};
  var LANG = HX._lang || doc.dataset.lang || 'pt';
  function T(k) {
    var s = HX[k] != null ? HX[k] : k, a = arguments;
    return String(s).replace(/\{(\d)\}/g, function (_, i) { return a[+i + 1]; });
  }

  // ------------------------------------------------------------ idioma: seletor e sugestão (nunca redireciona)
  var langs = HX._langs || {};
  function guarda(k) { try { localStorage.setItem('idioma', k); } catch (e) { /* sem armazenamento */ } }
  var sel_id = $('.idioma');
  if (sel_id) {
    $$('a[data-idioma]', sel_id).forEach(function (a) {
      a.addEventListener('click', function () { guarda(a.dataset.idioma); if (location.hash) a.href = a.href.split('#')[0] + location.hash; });
    });
    document.addEventListener('click', function (e) { if (sel_id.open && !sel_id.contains(e.target)) sel_id.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sel_id.open) { sel_id.open = false; sel_id.querySelector('summary').focus(); } });
  }
  (function () {
    var escolhido = null;
    try { escolhido = localStorage.getItem('idioma'); } catch (e) { return; }
    if (escolhido || !HX._sug || !sel_id) return;
    var quer = null;
    (navigator.languages || [navigator.language || '']).some(function (l) {
      var k = String(l).slice(0, 2).toLowerCase();
      if (langs[k]) { quer = k; return true; }
      return false;
    });
    if (!quer || quer === LANG) return;
    var alvo = sel_id.querySelector('a[data-idioma="' + quer + '"]'), t = HX._sug[quer];
    if (!alvo || !t) return;
    var b = document.createElement('div');
    b.className = 'sugere-idioma'; b.setAttribute('role', 'region'); b.setAttribute('aria-label', langs[quer].nome); b.lang = langs[quer].html;
    b.innerHTML = '<p>' + esc(t.txt) + '</p><a class="botao principal pequeno-btn" href="' + esc(alvo.getAttribute('href')) + '">' + esc(t.ir) +
      '</a><button type="button" class="botao pequeno-btn">' + esc(t.nao) + '</button>';
    b.querySelector('a').addEventListener('click', function () { guarda(quer); });
    b.querySelector('button').addEventListener('click', function () { guarda(LANG); b.remove(); });
    document.body.appendChild(b);
  })();

  // ------------------------------------------------------------ tema claro / escuro, com transição suave
  var tb = $('.tema-btn');
  if (tb) tb.addEventListener('click', function () {
    var t = doc.dataset.tema === 'claro' ? 'escuro' : 'claro';
    var troca = function () { doc.dataset.tema = t; };
    if (document.startViewTransition && !calmo) document.startViewTransition(troca); else troca();
    try { localStorage.setItem('tema', t); } catch (e) { /* sem armazenamento */ }
  });

  // ------------------------------------------------------------ menu principal e lista do manual no celular
  function alterna(btn, alvo) {
    if (!btn || !alvo) return;
    btn.addEventListener('click', function () {
      var a = alvo.classList.toggle('aberto');
      btn.setAttribute('aria-expanded', a ? 'true' : 'false');
    });
  }
  alterna($('.menu-btn'), document.getElementById('menu-principal'));
  alterna($('.lateral-btn'), $('.lateral-lista'));
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var m = document.getElementById('menu-principal');
    if (m && m.classList.contains('aberto')) { m.classList.remove('aberto'); $('.menu-btn').setAttribute('aria-expanded', 'false'); }
  });

  // ------------------------------------------------------------ busca
  var caixa = $('.busca'), campo = caixa && caixa.querySelector('input'),
    lista = caixa && caixa.querySelector('.busca-res'), indice = null, sel = 0, antes = null;
  function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function abre() {
    antes = document.activeElement;
    caixa.hidden = false; campo.value = ''; lista.innerHTML = ''; campo.focus();
    document.body.style.overflow = 'hidden';
    if (!indice) fetch(raiz + 'busca.json').then(function (r) { return r.json(); }).then(function (j) {
      indice = j.map(function (p) { return { p: p, t: norm(p.t), h: norm(p.h.join(' ')), x: norm(p.x) }; });
      if (campo.value) busca();
    }).catch(function () { lista.innerHTML = '<li class="vazio">' + esc(T('search_fail')) + '</li>'; });
  }
  function fecha() { caixa.hidden = true; document.body.style.overflow = ''; if (antes && antes.focus) antes.focus(); }
  function trecho(p, termos) {
    var x = p.x, i = norm(x).indexOf(termos[0]);
    if (i < 0) return x.slice(0, 120);
    var a = Math.max(0, i - 50);
    return (a ? '…' : '') + x.slice(a, i + 90) + '…';
  }
  function marca(tx, termos) {
    termos.forEach(function (t) {
      if (t.length > 1) tx = tx.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>');
    });
    return tx;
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
      var p = r[1].p;
      return '<li><a href="' + raiz + p.u + '"' + (i ? '' : ' class="sel"') + '>' + marca(esc(p.t), termos) +
        (p.g ? '<span class="g">' + esc(p.g) + '</span>' : '') + '<small>' + marca(esc(trecho(p, termos)), termos) + '</small></a></li>';
    }).join('') || '<li class="vazio">' + esc(T('search_none')) + '</li>';
  }
  if (caixa && bb) {
    bb.addEventListener('click', abre);
    caixa.addEventListener('click', function (e) { if (e.target === caixa) fecha(); });
    campo.addEventListener('input', busca);
    document.addEventListener('keydown', function (e) {
      var tag = (document.activeElement && document.activeElement.tagName) || '';
      if ((e.key === '/' || ((e.key || '').toLowerCase() === 'k' && (e.ctrlKey || e.metaKey))) && caixa.hidden && !/input|textarea|select/i.test(tag)) { e.preventDefault(); abre(); return; }
      if (caixa.hidden) return;
      var as = lista.querySelectorAll('a');
      if (e.key === 'Escape') fecha();
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!as.length) return;
        if (as[sel]) as[sel].classList.remove('sel');
        sel = (sel + (e.key === 'ArrowDown' ? 1 : as.length - 1)) % as.length;
        as[sel].classList.add('sel'); as[sel].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter' && as[sel]) { e.preventDefault(); location.href = as[sel].href; }
      else if (e.key === 'Tab') { e.preventDefault(); campo.focus(); }
    });
  }

  // ------------------------------------------------------------ copiar blocos de código
  if (navigator.clipboard) $$('.texto pre').forEach(function (pre) {
    if (pre.classList.contains('log')) return;
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'copiar'; b.innerHTML = I.copiar + '<span>' + T('copy') + '</span>';
    b.setAttribute('aria-label', T('copy_aria'));
    b.addEventListener('click', function () {
      var c = pre.querySelector('code') || pre;
      navigator.clipboard.writeText(c.innerText).then(function () {
        b.classList.add('ok'); b.innerHTML = I.ok + '<span>' + T('copied') + '</span>';
        setTimeout(function () { b.classList.remove('ok'); b.innerHTML = I.copiar + '<span>' + T('copy') + '</span>'; }, 1800);
      });
    });
    pre.appendChild(b);
  });

  // ------------------------------------------------------------ "nesta página": marca a seção em leitura
  var idx = $$('.indice a[href^="#"]');
  if (idx.length && 'IntersectionObserver' in window) {
    var porId = {}, vis = {};
    idx.forEach(function (a) { porId[decodeURIComponent(a.hash.slice(1))] = a; });
    var hs = $$('.doc h2[id], .doc h3[id]');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { vis[e.target.id] = e.isIntersecting; });
      var atual = null;
      hs.some(function (h) { if (vis[h.id] && porId[h.id]) { atual = h.id; return true; } return false; });
      if (atual) idx.forEach(function (a) { a.classList.toggle('atual', a === porId[atual]); });
    }, { rootMargin: '-70px 0px -65% 0px' });
    hs.forEach(function (h) { io.observe(h); });
  }

  // ------------------------------------------------------------ revelar ao rolar (com escalonamento)
  var rev = $$('[data-revelar]');
  if (rev.length) {
    if (calmo || !('IntersectionObserver' in window)) rev.forEach(function (el) { el.classList.add('visto'); });
    else {
      $$('[data-revelar-grupo]').forEach(function (g) {
        $$('[data-revelar]', g).forEach(function (el, i) { el.style.setProperty('--i', i % 6); });
      });
      var ro = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('visto'); ro.unobserve(e.target); } });
      }, { rootMargin: '0px 0px -6% 0px', threshold: .05 });
      rev.forEach(function (el) { ro.observe(el); });
    }
  }

  // ------------------------------------------------------------ contadores
  $$('[data-contar]').forEach(function (el) {
    var fim = +el.dataset.contar;
    if (calmo || !('IntersectionObserver' in window)) { el.textContent = fim; return; }
    var co = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      co.disconnect();
      var t0 = performance.now(), dur = 1100;
      (function passo(t) {
        var k = Math.min(1, Math.max(0, (t - t0) / dur));
        el.textContent = Math.round(fim * (1 - Math.pow(1 - k, 3)));
        if (k < 1) requestAnimationFrame(passo);
      })(t0);
    }, { threshold: .6 });
    co.observe(el);
  });

  // ------------------------------------------------------------ hero: inclinação do rádio e telas trocando
  var palco = $('.palco');
  if (palco && !calmo && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var pin = $('.palco-in', palco), pend = false, px = 0, py = 0;
    var zona = palco.closest('.hero-cine') || palco;
    zona.addEventListener('pointermove', function (e) {
      var r = palco.getBoundingClientRect();
      px = (e.clientX - (r.left + r.width / 2)) / window.innerWidth;
      py = (e.clientY - (r.top + r.height / 2)) / window.innerHeight;
      if (pend) return;
      pend = true;
      requestAnimationFrame(function () {
        pin.style.setProperty('--ry', (px * 14).toFixed(2) + 'deg');
        pin.style.setProperty('--rx', (-py * 9).toFixed(2) + 'deg');
        pend = false;
      });
    });
    zona.addEventListener('pointerleave', function () { pin.style.setProperty('--ry', '0deg'); pin.style.setProperty('--rx', '0deg'); });
  }
  $$('.tela-ciclo').forEach(function (box) {
    var imgs = $$('img', box), leg = palco && palco.querySelector('.palco-leg b'), k = 0, visivel = true;
    if (imgs.length < 2 || calmo) return;
    function carrega(im) { if (im.dataset.src) { im.src = im.dataset.src; im.removeAttribute('data-src'); } }
    setTimeout(function () { imgs.forEach(carrega); }, 1500);
    setInterval(function () {
      if (!visivel || document.hidden) return;
      imgs[k].classList.remove('ativo');
      k = (k + 1) % imgs.length;
      carrega(imgs[k]);
      imgs[k].classList.add('ativo');
      if (leg) leg.textContent = imgs[k].dataset.leg || '';
    }, 3200);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visivel = es[0].isIntersecting; }).observe(box);
  });

  // luz que segue o ponteiro nos cartões de recurso
  if (!calmo) $$('.recurso').forEach(function (c) {
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      c.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  // vídeo de fundo opcional (video[data-fundo]): só sem economia de dados e sem movimento reduzido
  $$('video[data-fundo]').forEach(function (v) {
    var c = navigator.connection;
    if (calmo || (c && (c.saveData || /2g/.test(c.effectiveType || '')))) return;
    v.muted = true; v.loop = true; v.playsInline = true; v.src = v.dataset.fundo;
    v.addEventListener('canplay', function () { v.classList.add('pronto'); v.play().catch(function () {}); }, { once: true });
  });

  // ------------------------------------------------------------ assistente: barra de passos
  // Lê o data-estado que o script do assistente põe em cada passo (aberto, bloqueado, feito); não mexe nele.
  var passos = $('ol.passos');
  if (passos) {
    var lis = $$('li.passo', passos).filter(function (li) { return li.parentNode === passos; });
    var nav = document.createElement('nav');
    nav.className = 'stepper'; nav.setAttribute('aria-label', T('steps'));
    nav.innerHTML = '<ol style="--n:' + lis.length + '">' + lis.map(function (li, i) {
      var h = li.querySelector('h2');
      return '<li><a href="#' + li.id + '"><span class="n">' + (i + 1) + '</span><span class="t">' + esc(h ? h.textContent : T('step', i + 1)) + '</span></a></li>';
    }).join('') + '</ol><div class="stepper-barra"><i></i></div>';
    passos.parentNode.insertBefore(nav, passos);
    var itens = $$('ol > li', nav), barra = $('.stepper-barra', nav);
    var pinta = function () {
      var atual = -1, feitos = 0;
      lis.forEach(function (li, i) {
        var e = li.dataset.estado;
        if (e === 'feito') feitos++;
        if (atual < 0 && e !== 'feito' && e !== 'bloqueado') atual = i;
      });
      lis.forEach(function (li, i) {
        var e = li.dataset.estado, it = itens[i], a = it.querySelector('a'), n = it.querySelector('.n');
        var st = e === 'feito' ? 'feito' : e === 'bloqueado' ? 'bloqueado' : i === atual ? 'atual' : 'aberto';
        li.classList.toggle('atual', i === atual);
        if (it.dataset.estado === st) return;
        it.dataset.estado = st;
        n.innerHTML = st === 'feito' ? I.ok : st === 'bloqueado' ? I.cadeado : String(i + 1);
        if (st === 'bloqueado') { a.setAttribute('aria-disabled', 'true'); a.tabIndex = -1; } else { a.removeAttribute('aria-disabled'); a.removeAttribute('tabindex'); }
        if (st === 'atual') a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current');
      });
      var p = lis.length ? (feitos + (atual >= 0 ? .5 : 0)) / lis.length : 1;
      barra.style.setProperty('--p', Math.min(100, Math.round(p * 100)) + '%');
    };
    nav.addEventListener('click', function (e) {
      var a = e.target.closest('a');
      if (a && a.getAttribute('aria-disabled') === 'true') e.preventDefault();
    });
    pinta();
    new MutationObserver(pinta).observe(passos, { subtree: true, attributes: true, attributeFilter: ['data-estado'] });
  }

  // assistente: este navegador fala com o cabo?
  var sup = document.getElementById('suporte');
  if (sup) {
    var movel = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);
    if ('serial' in navigator && !movel) {
      sup.innerHTML = I.ok + '<p>' + T('browser_ok') + '</p>';
      sup.hidden = false;
    } else if (movel) {
      sup.className = 'suporte ruim';
      sup.innerHTML = I.cadeado + '<p>' + T('browser_mobile') + '</p>';
      sup.hidden = false;
    }
  }

  // ------------------------------------------------------------ vídeos
  // Aceita o videos.json do site ({base, videos:[{id, titulo, mp4, ...}]}) e o do ramo site-media
  // ([{file, poster, subtitles, title, description, chapters:[{t,title}], duration}]).
  // Idiomas: título, descrição e capítulos podem vir como {"pt": .., "en": .., "es": ..}, como title_en, ou em
  // "i18n": {"en": {"title": ..}}. Legenda: "subtitles" (ou "vtt") como texto ou {"pt": "01-x.pt.vtt", "en": ..};
  // áudio: "audio" (ou "files") {"en": "01-x.en.mp4"}. Sem nada disso, procura 01-x.<idioma>.vtt e
  // 01-x.<idioma>.mp4 ao lado do arquivo em português; o que não existir cai no português.
  function hms(s) { s = Math.round(+s || 0); var m = Math.floor(s / 60), r = s % 60; return m + ':' + (r < 10 ? '0' : '') + r; }
  function loc(v, f) {
    if (!v) return '';
    var i = v.i18n && v.i18n[LANG];
    if (i && i[f] != null) return i[f];
    if (v[f + '_' + LANG] != null) return v[f + '_' + LANG];
    var y = v[f];
    if (y && typeof y === 'object' && !Array.isArray(y)) return y[LANG] || y.pt || '';
    return y;
  }
  function porIdioma(x) {               // texto ou {pt, en, es} -> {pt: .., en: ..}
    if (!x) return {};
    return typeof x === 'object' ? x : { pt: x };
  }
  function outroIdioma(nome, ext) {     // 01-x.mp4 / 01-x.pt.vtt -> 01-x.<idioma>.<ext>
    if (!nome) return null;
    return nome.replace(new RegExp('(\\.(pt|pt-br))?\\.' + ext + '$', 'i'), '.' + LANG + '.' + ext);
  }
  function normaliza(m, base) {
    if (Array.isArray(m)) return m.map(function (v, i) {
      var arq = porIdioma(v.file);
      return { id: (v.id || arq.pt || 'v' + i).replace(/\.mp4$/, ''), titulo: loc(v, 'title'), descricao: loc(v, 'description'),
        mp4: arq.pt, poster: v.poster, vtts: porIdioma(v.subtitles), audios: Object.assign({}, porIdioma(v.audio || v.files), arq),
        duracao: v.duration, vertical: v.vertical, base: base,
        capitulos: (loc(v, 'chapters') || []).map(function (c) { return { t: c.t, tempo: hms(c.t), titulo: loc(c, 'title') }; }) };
    });
    return (m.videos || []).map(function (v) {
      var arq = porIdioma(v.mp4);
      return { id: v.id, titulo: loc(v, 'titulo'), descricao: loc(v, 'descricao'), mp4: arq.pt, poster: v.poster,
        vtts: porIdioma(v.vtt), audios: Object.assign({}, porIdioma(v.audio), arq), duracao: v.duracao, vertical: v.vertical,
        base: site + (m.base || 'media/videos/'),
        capitulos: (loc(v, 'capitulos') || []).map(function (c) { return { t: c.t, tempo: c.tempo || hms(c.t), titulo: loc(c, 'titulo') }; }) };
    });
  }
  function existe(url) {
    return fetch(url, { method: 'HEAD' }).then(function (r) { return r.ok; }).catch(function () { return false; });
  }
  function versaoDoIdioma(v) {          // acha o áudio e a legenda do idioma da página, se existirem
    if (LANG === 'pt') { v.vttL = v.vtts.pt; return Promise.resolve(v); }
    var a = v.audios[LANG] || outroIdioma(v.mp4, 'mp4'), l = v.vtts[LANG] || outroIdioma(v.vtts.pt || v.mp4, 'vtt');
    return Promise.all([a ? existe(v.base + a) : false, l ? existe(v.base + l) : false]).then(function (ok) {
      if (ok[0]) v.mp4L = a;
      if (ok[1]) v.vttL = l;
      return v;
    });
  }
  function carregaVideos(alvo, max) {
    var dir = alvo.dataset.dir, mv = site + 'media/videos/';
    var primeiro = dir ? fetch(mv + dir + '/videos.json').then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { return normaliza(j, mv + dir + '/'); }) : Promise.reject(0);
    return primeiro.catch(function () {
      return fetch(site + 'videos.json').then(function (r) { return r.json(); }).then(function (j) { return normaliza(j, mv); });
    }).then(function (vs) {
      return Promise.all(vs.map(function (v) {
        return existe(v.base + v.mp4).then(function (ok) { return ok ? versaoDoIdioma(v) : null; });
      }));
    }).then(function (vs) { vs = vs.filter(Boolean); return max ? vs.slice(0, max) : vs; });
  }
  function cartao(v, i, link) {
    var caps = (v.capitulos || []).map(function (c) {
      return '<li><button type="button" data-v="' + i + '" data-t="' + (+c.t || 0) + '">' + esc(c.tempo || hms(c.t)) + '</button> ' + esc(c.titulo) + '</li>';
    }).join('');
    var dur = v.duracao ? '<span class="duracao">' + hms(v.duracao) + '</span>' : '';
    var capa = (v.poster ? '<img src="' + esc(v.base + v.poster) + '" alt="" loading="lazy" decoding="async">' : '') + '<span class="play">' + I.play + '</span>' + dur;
    var nota = LANG !== 'pt' && !v.mp4L && v.vttL && T('sub_note') ? '<p class="video-nota">' + esc(T('sub_note')) + '</p>' : '';
    return '<article class="video" id="' + esc(v.id) + '"' + (link ? ' data-revelar' : '') + '>' +
      (link ? '<a class="video-capa" href="' + link + '#' + esc(v.id) + '" aria-label="' + esc(T('watch', v.titulo)) + '">' + capa + '</a>'
        : '<button type="button" class="video-capa" data-v="' + i + '" aria-label="' + esc(T('watch', v.titulo)) + '">' + capa + '</button>') +
      '<div class="video-corpo"><h3>' + esc(v.titulo) + '</h3><p>' + esc(v.descricao || '') + '</p>' + nota +
      (caps && !link ? '<details><summary>' + esc(T('chapters')) + '</summary><ol class="caps">' + caps + '</ol></details>' : '') + '</div></article>';
  }
  function trilha(arq, k, padrao) {
    var l = langs[k] || { html: k, nome: k };
    return '<track kind="subtitles" srclang="' + esc(l.html) + '" label="' + esc(l.nome) + '" src="' + esc(arq) + '"' + (padrao ? ' default' : '') + '>';
  }
  function toca(v, card, t) {
    var el = card.querySelector('video');
    if (!el) {
      el = document.createElement('video');
      el.controls = true; el.preload = 'metadata'; el.playsInline = true;
      if (v.vertical) el.className = 'vertical';
      if (v.poster) el.poster = v.base + v.poster;
      // legenda do idioma ligada quando o áudio é o português; com áudio no idioma, as legendas ficam disponíveis, desligadas
      var tr = '';
      if (v.vttL && LANG !== 'pt') tr += trilha(v.base + v.vttL, LANG, !v.mp4L);
      if (v.vtts.pt) tr += trilha(v.base + v.vtts.pt, 'pt', LANG === 'pt');
      el.innerHTML = '<source src="' + esc(v.base + (v.mp4L || v.mp4)) + '" type="video/mp4">' + tr;
      card.querySelector('.video-capa').replaceWith(el);
    }
    if (t != null) { var go = function () { el.currentTime = t; }; if (el.readyState >= 1) go(); else el.addEventListener('loadedmetadata', go, { once: true }); }
    el.play().catch(function () {});
  }
  var vw = document.getElementById('lista-videos');
  if (vw) {
    var vazio = document.getElementById('sem-videos');
    carregaVideos(vw).then(function (vs) {
      if (!vs.length) { if (vazio) vazio.hidden = false; return; }
      vw.innerHTML = vs.map(function (v, i) { return cartao(v, i, ''); }).join('');
      vw.addEventListener('click', function (e) {
        var b = e.target.closest('[data-v]');
        if (b) toca(vs[+b.dataset.v], b.closest('.video'), b.dataset.t != null ? +b.dataset.t : null);
      });
      if (location.hash) { var alvo = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (alvo) alvo.scrollIntoView(); }
    }).catch(function () { if (vazio) vazio.hidden = false; });
  }
  var vt = document.getElementById('videos-teaser');
  if (vt) {
    carregaVideos(vt, +vt.dataset.max || 3).then(function (vs) {
      if (!vs.length) return;
      vt.innerHTML = vs.map(function (v, i) { return cartao(v, i, raiz + 'videos.html'); }).join('');
      var sec = vt.closest('[data-se-tiver]'); if (sec) sec.hidden = false;
      $$('[data-revelar]', vt).forEach(function (el, i) { el.style.setProperty('--i', i); setTimeout(function () { el.classList.add('visto'); }, 60); });
    }).catch(function () {});
  }
})();
