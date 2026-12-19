#!/usr/bin/env python3
"""Gerador do site (só biblioteca padrão do Python 3.9+).

    python3 site/gen.py                 # gera em site/_site
    python3 site/gen.py --out DIR       # gera em DIR

Lê site/site.json (nome, cores, menu, rodapé) e as páginas de site/src/*.md e site/src/manual/*.md.
Cada página começa com um bloco de cabeçalho:

    ---
    title: Título da página
    description: Uma linha para buscadores e redes
    order: 10            (só no manual: posição na barra lateral)
    group: Básico        (só no manual: grupo da barra lateral)
    ---

O Markdown aceito é o de sempre: títulos, parágrafos, listas, tabelas, blocos de código, imagens, links,
**negrito**, *itálico*, `código`, avisos (> [!AVISO], > [!DICA], > [!NOTA]) e HTML cru (linhas que começam
com <). Os arquivos de site/static/ e site/src/img/ são copiados como estão.
Também gera busca.json (índice da busca), sitemap.xml, robots.txt e 404.html.
"""
import argparse
import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------------------------------ Markdown
def slug(t):
    t = t.lower()
    rep = str.maketrans('áàâãäéèêëíìîïóòôõöúùûüçñ', 'aaaaaeeeeiiiiooooouuuucn')
    t = t.translate(rep)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[^a-z0-9]+', '-', t).strip('-')
    return t or 'secao'


def inline(s):
    out, i = [], 0
    codes = []

    def keep_code(m):
        codes.append('<code>' + html.escape(m.group(1)) + '</code>')
        return '\x00%d\x00' % (len(codes) - 1)
    s = re.sub(r'`([^`]+)`', keep_code, s)
    raw = []

    def keep_raw(m):
        raw.append(m.group(0))
        return '\x01%d\x01' % (len(raw) - 1)
    s = re.sub(r'<(/?[a-zA-Z][^<>]*)>', keep_raw, s)
    s = html.escape(s, quote=False)
    s = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)',
               lambda m: '<img src="%s" alt="%s" loading="lazy"%s>' % (
                   m.group(2), html.escape(m.group(1)), ' title="%s"' % m.group(3) if m.group(3) else ''), s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: link(m.group(1), m.group(2)), s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], s)
    s = re.sub(r'\x01(\d+)\x01', lambda m: raw[int(m.group(1))], s)
    return s


def link(text, href):
    ext = href.startswith('http')
    return '<a href="%s"%s>%s</a>' % (href, ' rel="noopener" target="_blank"' if ext else '', text)


CALLOUT = {'AVISO': ('aviso', 'Atenção'), 'PERIGO': ('perigo', 'Cuidado'), 'DICA': ('dica', 'Dica'),
           'NOTA': ('nota', 'Nota'), 'TESTE': ('teste', 'Em teste')}


def markdown(text):
    """-> (html, [(nível, título, id)])"""
    lines = text.split('\n')
    out, heads, i = [], [], 0
    used = set()

    def para(buf):
        if buf:
            out.append('<p>' + inline(' '.join(x.strip() for x in buf)) + '</p>')

    buf = []
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            para(buf); buf = []; i += 1; continue
        if s.startswith('```'):
            para(buf); buf = []
            lang = s[3:].strip()
            j = i + 1
            code = []
            while j < len(lines) and not lines[j].strip().startswith('```'):
                code.append(lines[j]); j += 1
            out.append('<pre><code%s>%s</code></pre>' % (' class="lang-%s"' % lang if lang else '',
                                                         html.escape('\n'.join(code))))
            i = j + 1; continue
        m = re.match(r'^(#{1,4})\s+(.*?)\s*(?:\{#([\w-]+)\})?$', s)
        if m:
            para(buf); buf = []
            n = len(m.group(1))
            title = m.group(2)
            hid = m.group(3) or slug(title)
            base, k = hid, 2
            while hid in used:
                hid = '%s-%d' % (base, k); k += 1
            used.add(hid)
            heads.append((n, re.sub(r'<[^>]+>|`|\*', '', title), hid))
            anchor = '' if n == 1 else '<a class="ancora" href="#%s" aria-label="Link para esta seção">#</a>' % hid
            out.append('<h%d id="%s">%s%s</h%d>' % (n, hid, inline(title), anchor, n))
            i += 1; continue
        if s.startswith('>'):
            para(buf); buf = []
            block = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                block.append(lines[i].strip()[1:].lstrip()); i += 1
            kind = None
            mm = re.match(r'^\[!(\w+)\]\s*(.*)$', block[0]) if block else None
            if mm and mm.group(1).upper() in CALLOUT:
                kind = mm.group(1).upper()
                block[0] = mm.group(2)
            inner, _ = markdown('\n'.join(block))
            if kind:
                cls, label = CALLOUT[kind]
                out.append('<aside class="aviso %s" role="note"><p class="aviso-tit">%s</p>%s</aside>' % (cls, label, inner))
            else:
                out.append('<blockquote>%s</blockquote>' % inner)
            continue
        if s.startswith('|') and i + 1 < len(lines) and re.match(r'^\|?\s*:?-{2,}', lines[i + 1].strip()):
            para(buf); buf = []
            def cells(r):
                r = r.strip().strip('|')
                return [c.strip() for c in re.split(r'(?<!\\)\|', r)]
            head = cells(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(cells(lines[i])); i += 1
            t = ['<div class="tabela"><table><thead><tr>']
            t += ['<th>%s</th>' % inline(c) for c in head]
            t.append('</tr></thead><tbody>')
            for r in rows:
                t.append('<tr>' + ''.join('<td>%s</td>' % inline(c.replace('\\|', '|')) for c in r) + '</tr>')
            t.append('</tbody></table></div>')
            out.append(''.join(t))
            continue
        if re.match(r'^([-*]|\d+\.)\s+', s):
            para(buf); buf = []
            ordered = bool(re.match(r'^\d+\.', s))
            items = []
            while i < len(lines):
                t = lines[i]
                st = t.strip()
                if re.match(r'^([-*]|\d+\.)\s+', st) and (len(t) - len(t.lstrip())) < 2:
                    items.append(re.sub(r'^([-*]|\d+\.)\s+', '', st)); i += 1
                elif st and (len(t) - len(t.lstrip())) >= 2 and items:
                    items[-1] += '\n' + t[2:] if not re.match(r'^\s*([-*]|\d+\.)\s', t) else '\n' + t.lstrip()[0:0] + t[2:]
                    i += 1
                else:
                    break
            tag = 'ol' if ordered else 'ul'
            parts = []
            for it in items:
                if '\n' in it:
                    first, rest = it.split('\n', 1)
                    sub, _ = markdown(rest)
                    parts.append('<li>%s%s</li>' % (inline(first), sub))
                else:
                    parts.append('<li>%s</li>' % inline(it))
            out.append('<%s>%s</%s>' % (tag, ''.join(parts), tag))
            continue
        if s.startswith('<'):
            para(buf); buf = []
            block = []
            while i < len(lines) and lines[i].strip():
                block.append(lines[i]); i += 1
            out.append('\n'.join(block))
            continue
        if re.match(r'^-{3,}$', s):
            para(buf); buf = []
            out.append('<hr>'); i += 1; continue
        buf.append(ln); i += 1
    para(buf)
    return '\n'.join(out), heads


def front(text):
    meta = {}
    if text.startswith('---\n'):
        end = text.index('\n---', 4)
        for ln in text[4:end].split('\n'):
            if ':' in ln:
                k, v = ln.split(':', 1)
                meta[k.strip()] = v.strip()
        text = text[end + 4:].lstrip('\n')
    return meta, text


def plain(h):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


# ------------------------------------------------------------------------------------------ páginas
def rel(depth):
    return '../' * depth if depth else './'


def page_html(cfg, meta, body, path, depth, sidebar='', toc=''):
    R = rel(depth)
    title = meta.get('title', cfg['name'])
    full = title if title == cfg['name'] else '%s | %s' % (title, cfg['name'])
    desc = meta.get('description', cfg['description'])
    url = cfg['url'].rstrip('/') + '/' + ('' if path == 'index.html' else path)
    nav = []
    cur = meta.get('nav', '')
    for item in cfg['nav']:
        here = ' aria-current="page"' if item['key'] == cur else ''
        nav.append('<li><a href="%s%s"%s>%s</a></li>' % (R, item['href'], here, item['label']))
    foot_links = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (p['url'], p['name'])
                         for p in cfg['projects'])
    social = ''.join('<li><a href="%s" rel="noopener me" target="_blank">%s</a></li>' % (p['url'], p['name'])
                     for p in cfg['social'])
    layout = 'com-lateral' if sidebar else 'simples'
    main = body
    if sidebar:
        main = ('<div class="manual"><nav class="lateral" aria-label="Seções do manual">%s</nav>'
                '<div class="conteudo"><article class="texto">%s</article>%s</div></div>') % (sidebar, body, toc)
    elif meta.get('wide') != 'yes':
        main = '<article class="texto">%s</article>' % body
    return TEMPLATE.format(
        lang='pt-BR', full=html.escape(full), desc=html.escape(desc), url=url, R=R, name=cfg['name'],
        short=cfg['short'], og=cfg['url'].rstrip('/') + '/img/og.png', accent=cfg['accent'], nav=''.join(nav),
        main=main, layout=layout, repo=cfg['repo'], foot_links=foot_links, social=social, credit=cfg['credit'],
        extra=cfg.get('footer_note', ''), year=cfg.get('year', '2026'), theme_color=cfg['theme_color'],
        head_extra=meta.get('head', ''), home=cfg['home_label'])


TEMPLATE = '''<!DOCTYPE html>
<html lang="{lang}" data-tema="escuro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{theme_color}">
<link rel="icon" href="{R}img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{R}img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{R}img/apple-touch-icon.png">
<link rel="stylesheet" href="{R}css/site.css">
<style>:root{{--acento:{accent}}}</style>
<script>try{{var t=localStorage.getItem('tema');if(t)document.documentElement.dataset.tema=t}}catch(e){{}}</script>
{head_extra}
</head>
<body class="{layout}">
<a class="pular" href="#principal">Pular para o conteúdo</a>
<header class="topo">
  <div class="topo-in">
    <a class="marca" href="{R}index.html" aria-label="{home}"><img src="{R}img/favicon.svg" alt="" width="28" height="28"><span>{short}</span></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="menu-principal" aria-label="Abrir o menu">☰</button>
    <nav id="menu-principal" aria-label="Principal"><ul>{nav}</ul></nav>
    <button class="busca-btn" aria-label="Buscar no site" data-raiz="{R}">⌕ <span>Buscar</span></button>
    <button class="tema-btn" aria-label="Alternar tema claro e escuro" title="Tema claro ou escuro">◐</button>
  </div>
</header>
<main id="principal">
{main}
</main>
<footer class="rodape">
  <div class="rodape-in">
    <div>
      <p class="rodape-tit">{name}</p>
      <p>{credit}</p>
      <p><a href="https://github.com/{repo}" rel="noopener" target="_blank">Código no GitHub</a> · <a href="https://github.com/{repo}/releases" rel="noopener" target="_blank">Versões</a> · <a href="https://github.com/{repo}/issues" rel="noopener" target="_blank">Relatar um problema</a></p>
      <p class="pequeno">{extra}</p>
    </div>
    <div>
      <p class="rodape-tit">Outros projetos</p>
      <ul>{foot_links}</ul>
      <p><a href="{R}projetos.html">Todos os projetos</a></p>
    </div>
    <div>
      <p class="rodape-tit">Redes</p>
      <ul>{social}</ul>
    </div>
  </div>
</footer>
<div class="busca" hidden role="dialog" aria-modal="true" aria-label="Busca">
  <div class="busca-caixa">
    <input type="search" placeholder="Buscar no manual (tecla, menu, app...)" aria-label="Termo da busca">
    <ol class="busca-res" aria-live="polite"></ol>
    <p class="pequeno">Esc fecha. Setas escolhem, Enter abre.</p>
  </div>
</div>
<script src="{R}js/site.js" defer></script>
</body>
</html>
'''


def build(out):
    cfg = json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))
    src = os.path.join(HERE, 'src')
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    for d in ('static', os.path.join('src', 'img')):
        p = os.path.join(HERE, d)
        if os.path.isdir(p):
            dest = out if d == 'static' else os.path.join(out, 'img')
            shutil.copytree(p, dest, dirs_exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.json'):
            shutil.copy(os.path.join(src, f), os.path.join(out, f))

    index, pages = [], []
    # o manual: barra lateral por grupo e ordem
    man = []
    mdir = os.path.join(src, 'manual')
    if os.path.isdir(mdir):
        for f in sorted(os.listdir(mdir)):
            if f.endswith('.md'):
                meta, text = front(open(os.path.join(mdir, f), encoding='utf-8').read())
                man.append((float(meta.get('order', 99)), f[:-3], meta, text))
    man.sort(key=lambda x: (x[0], x[1]))

    def sidebar(cur):
        groups, order = {}, []
        for _, name, meta, _t in man:
            g = meta.get('group', 'Manual')
            if g not in groups:
                groups[g] = []; order.append(g)
            groups[g].append((name, meta['title']))
        h = ['<button class="lateral-btn" aria-expanded="false">Seções do manual</button><div class="lateral-lista">']
        for g in order:
            h.append('<p class="lateral-g">%s</p><ul>' % g)
            for name, t in groups[g]:
                here = ' aria-current="page"' if name == cur else ''
                h.append('<li><a href="%s.html"%s>%s</a></li>' % (name, here, t))
            h.append('</ul>')
        h.append('</div>')
        return ''.join(h)

    for k, (_, name, meta, text) in enumerate(man):
        body, heads = markdown(text)
        prev = man[k - 1] if k else None
        nxt = man[k + 1] if k + 1 < len(man) else None
        pn = '<nav class="ant-prox" aria-label="Página anterior e próxima">'
        pn += '<a href="%s.html">← %s</a>' % (prev[1], prev[2]['title']) if prev else '<span></span>'
        pn += '<a href="%s.html">%s →</a>' % (nxt[1], nxt[2]['title']) if nxt else '<span></span>'
        pn += '</nav>'
        subs = [h for h in heads if h[0] in (2, 3)]
        toc = ''
        if len(subs) > 2:
            toc = '<nav class="indice" aria-label="Nesta página"><p>Nesta página</p><ul>%s</ul></nav>' % ''.join(
                '<li class="n%d"><a href="#%s">%s</a></li>' % (n, hid, html.escape(t)) for n, t, hid in subs)
        meta.setdefault('nav', 'manual')
        path = 'manual/%s.html' % name
        pages.append((path, page_html(cfg, meta, body + pn, path, 1, sidebar(name), toc)))
        index.append(dict(u=path, t=meta['title'], g=meta.get('group', ''), h=[t for n, t, _ in heads if n > 1],
                          x=plain(body)[:4000]))

    for f in sorted(os.listdir(src)):
        if not f.endswith('.md'):
            continue
        meta, text = front(open(os.path.join(src, f), encoding='utf-8').read())
        body, heads = markdown(text)
        path = f[:-3] + '.html'
        pages.append((path, page_html(cfg, meta, body, path, 0)))
        if f[:-3] not in ('404',):
            index.append(dict(u=path, t=meta.get('title', ''), g='', h=[t for n, t, _ in heads if n > 1],
                              x=plain(body)[:3000]))

    bad = []
    for path, h in pages:
        if '—' in h:
            bad.append(path)
        p = os.path.join(out, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if path == '404.html':   # servida em qualquer profundidade: endereços absolutos
            base = cfg['url'].rstrip('/') + '/'
            h = h.replace('href="./', 'href="' + base).replace('src="./', 'src="' + base).replace(
                'data-raiz="./"', 'data-raiz="%s"' % base)
        open(p, 'w', encoding='utf-8').write(h)
    if bad:
        sys.exit('travessão (em dash) encontrado em: ' + ', '.join(bad))
    json.dump(index, open(os.path.join(out, 'busca.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    base = cfg['url'].rstrip('/') + '/'
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, _ in pages:
        if path != '404.html':
            sm.append('<url><loc>%s%s</loc></url>' % (base, '' if path == 'index.html' else path))
    sm.append('</urlset>')
    open(os.path.join(out, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % base)
    open(os.path.join(out, '.nojekyll'), 'w').close()
    print('%d páginas em %s' % (len(pages), out))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, '_site'))
    build(ap.parse_args().out)
