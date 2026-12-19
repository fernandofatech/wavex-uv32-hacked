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


def svg(path, cls='ic'):
    return ('<svg class="%s" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (cls, path)


ICON = {
    'aviso': svg('<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>'),
    'perigo': svg('<path d="M7.9 2h8.2L22 7.9v8.2L16.1 22H7.9L2 16.1V7.9z"/><path d="M12 8v4M12 16h.01"/>'),
    'dica': svg('<path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1V17h6v-.2c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2z"/>'),
    'nota': svg('<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>'),
    'teste': svg('<path d="M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9V3"/><path d="M7 15h10"/>'),
    'busca': svg('<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>'),
    'sol': svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>', 'ic sol'),
    'lua': svg('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>', 'ic lua'),
    'menu': svg('<path d="M4 6h16M4 12h16M4 18h16"/>'),
    'fechar': svg('<path d="M18 6 6 18M6 6l12 12"/>'),
    'seta': svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    'volta': svg('<path d="M19 12H5M11 18l-6-6 6-6"/>'),
    'baixar': svg('<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'),
    'usb': svg('<path d="M12 2v14M8 6l4-4 4 4M7 12v2a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-2"/><circle cx="12" cy="19" r="2.5"/>'),
    'github': '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="currentColor"><path d="M12 .5a11.5 11.5 0 0 0-3.6 22.4c.6.1.8-.3.8-.6v-2c-3.2.7-3.9-1.5-3.9-1.5-.5-1.3-1.3-1.7-1.3-1.7-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.6-.3-5.3-1.3-5.3-5.7 0-1.3.5-2.3 1.2-3.1-.1-.3-.5-1.5.1-3.1 0 0 1-.3 3.2 1.2a11 11 0 0 1 5.8 0c2.2-1.5 3.2-1.2 3.2-1.2.6 1.6.2 2.8.1 3.1.8.8 1.2 1.8 1.2 3.1 0 4.4-2.7 5.4-5.3 5.7.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A11.5 11.5 0 0 0 12 .5z"/></svg>',
    'linkedin': '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="currentColor"><path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.3V9h3.4v1.6h.1c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5v6.2zM5.3 7.4a2.1 2.1 0 1 1 0-4.2 2.1 2.1 0 0 1 0 4.2zM7.1 20.5H3.6V9h3.5v11.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z"/></svg>',
    'web': svg('<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>'),
    'radio': svg('<rect x="5" y="8" width="14" height="14" rx="2"/><path d="M9 8V2M9 13h6M9 17h6"/>'),
    'escudo': svg('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>'),
    'livro': svg('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
    'play': '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="currentColor"><path d="M8 5.1v13.8a1 1 0 0 0 1.5.9l10.6-6.9a1 1 0 0 0 0-1.7L9.5 4.2A1 1 0 0 0 8 5.1z"/></svg>',
}
ICON['projeto'] = ICON['radio']

CALLOUT = {'AVISO': ('aviso', 'Atenção'), 'PERIGO': ('perigo', 'Perigo'), 'DICA': ('dica', 'Dica'),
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
            out.append('<pre tabindex="0"><code%s>%s</code></pre>' % (' class="lang-%s"' % lang if lang else '',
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
            anchor = '' if n == 1 else '<a class="ancora" href="#%s" aria-label="Link para esta seção"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg></a>' % hid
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
                out.append('<aside class="aviso %s" role="note"><p class="aviso-tit">%s%s</p>%s</aside>' % (
                    cls, ICON.get(cls, ICON['nota']), label, inner))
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


def jpeg_size(path):
    """(largura, altura) de um JPEG, lendo só o cabeçalho."""
    with open(path, 'rb') as f:
        d = f.read(65536)
    i = 2
    while i < len(d) - 9:
        if d[i] != 0xFF:
            i += 1; continue
        mk = d[i + 1]
        ln = d[i + 2] << 8 | d[i + 3]
        if mk in (0xC0, 0xC1, 0xC2):
            return (d[i + 7] << 8 | d[i + 8], d[i + 5] << 8 | d[i + 6])
        i += 2 + ln
    return (0, 0)


def picture(R, name, alt, cls='', eager=False, sizes=''):
    """<picture> com AVIF, WebP e JPEG de img/hero/<name>.*; largura e altura lidas do JPEG."""
    jpg = os.path.join(HERE, 'src', 'img', 'hero', name + '.jpg')
    w, h = jpeg_size(jpg) if os.path.exists(jpg) else (0, 0)
    base = R + 'img/hero/' + name
    return ('<picture%s><source type="image/avif" srcset="%s.avif"><source type="image/webp" srcset="%s.webp">'
            '<img src="%s.jpg" width="%d" height="%d" alt="%s"%s%s></picture>') % (
        ' class="%s"' % cls if cls else '', base, base, base, w, h, html.escape(alt),
        ' fetchpriority="high"' if eager else ' loading="lazy"', ' decoding="async"')


def troca_urls(texto, troca):
    for de, para in troca.items():
        texto = texto.replace(de, para)
    return texto


def versao_arquivo(rel_path):
    """Oito letras do SHA-256 do arquivo: muda o endereço quando o arquivo muda (cache do navegador)."""
    import hashlib
    try:
        return hashlib.sha256(open(os.path.join(HERE, rel_path), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'


def tira_titulo(body):
    """Separa o primeiro <h1> e o parágrafo logo depois dele (vira o banner da página)."""
    m = re.match(r'\s*(<h1 id="[^"]*">.*?</h1>)\s*(<p>.*?</p>)?', body, flags=re.S)
    if not m:
        return '', '', body
    return m.group(1), m.group(2) or '', body[m.end():]


def banner(cfg, meta, h1, lead, R):
    img = meta.get('banner', '')
    alt = cfg.get('banner_alt', {}).get(img, '')
    pic = picture(R, 'banner-' + img, alt, 'banner-img', eager=True) if img and img != 'yes' else ''
    kicker = meta.get('kicker', '')
    lead = lead.replace('<p>', '<p class="lead">', 1) if lead else ''
    return ('<section class="banner%s"><div class="aurora" aria-hidden="true"><i></i><i></i><i></i></div>'
            '<div class="banner-in"><div class="banner-txt">%s%s%s</div>%s</div></section>') % (
        ' com-img' if pic else '', '<p class="kicker">%s</p>' % kicker if kicker else '', h1.replace('<h1', '<h1 class="titulo-anim"', 1),
        lead, pic)


def timeline(body):
    """Cada <h2> vira um item da linha do tempo (página de versões)."""
    parts = re.split(r'(?=<h2 id=)', body)
    head, items = parts[0], parts[1:]
    if not items:
        return body
    out = [head, '<ol class="linha-tempo">']
    for k, it in enumerate(items):
        out.append('<li class="lt-item%s" data-revelar><span class="lt-ponto" aria-hidden="true"></span>'
                   '<div class="lt-cartao">%s</div></li>' % (' lt-atual' if k == 0 else '', it))
    out.append('</ol>')
    return ''.join(out)


def social_icon(url):
    if 'github.com' in url:
        return ICON['github']
    if 'linkedin.com' in url:
        return ICON['linkedin']
    if 'qrz.com' in url:
        return ICON['radio']
    return ICON['web']


def page_html(cfg, meta, body, path, depth, sidebar='', toc='', crumbs=''):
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
    social = ''.join('<li><a href="%s" rel="noopener me" target="_blank">%s<span>%s</span></a></li>' % (
        p['url'], social_icon(p['url']), p['name']) for p in cfg['social'])
    site_links = ''.join('<li><a href="%s%s">%s</a></li>' % (R, i['href'], i['label']) for i in cfg['nav'][1:])
    layout = 'com-lateral' if sidebar else 'simples'
    if meta.get('layout') == 'timeline':
        body = timeline(body)
    top = ''
    if meta.get('banner'):
        h1, lead, body = tira_titulo(body)
        top = banner(cfg, meta, h1, lead, R)
    main = body
    if sidebar:
        main = ('<div class="manual"><nav class="lateral" aria-label="Seções do manual">%s</nav>'
                '<div class="conteudo"><article class="texto doc">%s%s</article>%s</div></div>') % (sidebar, crumbs, body, toc)
    elif meta.get('wide') != 'yes':
        main = '<article class="texto">%s</article>' % body
    main = top + main
    og_key = meta.get('og') or meta.get('nav', '')
    og = 'og/og-%s.jpg' % og_key
    if not os.path.exists(os.path.join(HERE, 'src', 'img', og)):
        og = 'og/og-inicio.jpg' if os.path.exists(os.path.join(HERE, 'src', 'img', 'og', 'og-inicio.jpg')) else 'og.png'
    ld = ''
    if path == 'index.html':
        ld = '<script type="application/ld+json">%s</script>' % json.dumps({
            '@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': cfg['name'],
            'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Firmware',
            'description': cfg['description'], 'url': cfg['url'], 'inLanguage': 'pt-BR',
            'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'BRL'},
            'author': {'@type': 'Person', 'name': cfg.get('author', 'Fernando Moretes')}}, ensure_ascii=False)
    style = ':root{--acento:%s;--acento-2:%s}[data-tema="claro"]{--acento:%s}' % (
        cfg['accent'], cfg.get('accent2', cfg['accent']), cfg.get('accent_light', cfg['accent']))
    return TEMPLATE.format(
        lang='pt-BR', full=html.escape(full), desc=html.escape(desc), url=url, R=R, name=cfg['name'],
        short=cfg['short'], og=cfg['url'].rstrip('/') + '/img/' + og, style=style, nav=''.join(nav),
        main=main, layout=layout, repo=cfg['repo'], foot_links=foot_links, social=social, credit=cfg['credit'],
        extra=cfg.get('footer_note', ''), year=cfg.get('year', '2026'), theme_color=cfg['theme_color'],
        head_extra=meta.get('head', ''), home=cfg['home_label'], site_links=site_links, ld=ld,
        cta=cfg.get('cta_href', 'instalar-navegador.html'), page=meta.get('nav', '') or 'none',
        i_busca=ICON['busca'], i_sol=ICON['sol'], i_lua=ICON['lua'], i_menu=ICON['menu'],
        i_github=ICON['github'], i_usb=ICON['usb'], logo=LOGO.format(R=R),
        v_css=versao_arquivo('static/css/site.css'), v_js=versao_arquivo('static/js/site.js'),
        hub='<li><a class="hub" href="%s" rel="noopener" target="_blank">%s</a></li>' % (cfg['hub']['url'], cfg['hub']['name']) if cfg.get('hub') else '')


LOGO = '<img src="{R}img/favicon.svg" alt="" width="30" height="30">'

TEMPLATE = '''<!DOCTYPE html>
<html lang="{lang}" data-tema="escuro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{full}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="{theme_color}">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="{R}img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{R}img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{R}img/apple-touch-icon.png">
<link rel="preload" href="{R}fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}css/site.css?v={v_css}">
<style>{style}</style>
<script>(function(d){{d.className+=' js';try{{var t=localStorage.getItem('tema');if(t)d.dataset.tema=t}}catch(e){{}}}})(document.documentElement)</script>
{ld}
{head_extra}
</head>
<body class="{layout} pg-{page}">
<a class="pular" href="#principal">Pular para o conteúdo</a>
<header class="topo">
  <div class="topo-in">
    <a class="marca" href="{R}index.html" aria-label="{home}">{logo}<span>{short}</span></a>
    <nav id="menu-principal" aria-label="Principal"><ul>{nav}</ul></nav>
    <div class="topo-acoes">
      <button class="busca-btn" type="button" aria-label="Buscar no site (atalho: barra ou Ctrl K)" data-raiz="{R}">{i_busca}<span>Buscar</span><kbd>/</kbd></button>
      <button class="tema-btn" type="button" aria-label="Alternar tema claro e escuro" title="Tema claro ou escuro">{i_sol}{i_lua}</button>
      <a class="botao principal pequeno-btn topo-cta" href="{R}{cta}">{i_usb}<span>Instalar</span></a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu-principal" aria-label="Abrir o menu">{i_menu}</button>
    </div>
  </div>
</header>
<main id="principal">
{main}
</main>
<footer class="rodape">
  <div class="rodape-in">
    <div class="rodape-marca">
      <a class="marca" href="{R}index.html" aria-label="{home}">{logo}<span>{name}</span></a>
      <p>{credit}</p>
      <p class="pequeno">{extra}</p>
      <p class="rodape-gh"><a href="https://github.com/{repo}" rel="noopener" target="_blank">{i_github}<span>Código no GitHub</span></a></p>
    </div>
    <nav aria-label="Este site">
      <p class="rodape-tit">Este site</p>
      <ul>{site_links}<li><a href="{R}projetos.html">Outros projetos</a></li><li><a href="https://github.com/{repo}/issues" rel="noopener" target="_blank">Relatar um problema</a></li></ul>
    </nav>
    <nav aria-label="Outros projetos">
      <p class="rodape-tit">Outros projetos</p>
      <ul>{foot_links}{hub}</ul>
    </nav>
    <nav aria-label="Redes">
      <p class="rodape-tit">Autor</p>
      <ul class="redes">{social}</ul>
    </nav>
  </div>
  <div class="rodape-base"><p>{year} · Projeto aberto e sem fins comerciais. Feito sem rastreadores e sem cookies.</p></div>
</footer>
<div class="busca" hidden role="dialog" aria-modal="true" aria-label="Busca">
  <div class="busca-caixa">
    <div class="busca-campo">{i_busca}<input type="search" placeholder="Buscar no site (tecla, menu, app...)" aria-label="Termo da busca" autocomplete="off"><kbd>Esc</kbd></div>
    <ol class="busca-res" aria-live="polite"></ol>
    <p class="busca-dica"><span><kbd>↑</kbd><kbd>↓</kbd> escolhem</span><span><kbd>Enter</kbd> abre</span><span><kbd>Esc</kbd> fecha</span></p>
  </div>
</div>
<script src="{R}js/site.js?v={v_js}" defer></script>
</body>
</html>
'''


def build(out):
    cfg = json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))
    # Enquanto o DNS dos domínios próprios não existe, "enderecos" troca cada domínio pelo endereço
    # github.io (canônico, Open Graph, sitemap, links entre os sites) e esconde o link do hub.
    # Com o DNS no ar, apague "enderecos" do site.json: tudo volta para os domínios, com base "/".
    troca = cfg.pop('enderecos', None) or {}
    if troca:
        cfg = json.loads(troca_urls(json.dumps(cfg, ensure_ascii=False), troca))
        cfg.pop('hub', None)
    if 'base' not in cfg:   # raiz do site no servidor, tirada do endereço público
        from urllib.parse import urlparse
        cfg['base'] = urlparse(cfg['url']).path.rstrip('/') + '/'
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
        h = ['<button class="lateral-btn" type="button" aria-expanded="false" aria-controls="lateral-lista">'
             '<span>Seções do manual</span>%s</button><div class="lateral-lista" id="lateral-lista">' % ICON['menu']]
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
        pn += ('<a class="ap-ant" href="%s.html"><small>%sAnterior</small><span>%s</span></a>' % (
            prev[1], ICON['volta'], prev[2]['title'])) if prev else '<span></span>'
        pn += ('<a class="ap-prox" href="%s.html"><small>Próxima%s</small><span>%s</span></a>' % (
            nxt[1], ICON['seta'], nxt[2]['title'])) if nxt else '<span></span>'
        pn += '</nav>'
        crumbs = ('<nav class="migalhas" aria-label="Você está em"><a href="index.html">Manual</a><span aria-hidden="true">/</span>'
                  '<span>%s</span></nav>') % html.escape(meta.get('group', 'Manual'))
        subs = [h for h in heads if h[0] in (2, 3)]
        toc = ''
        if len(subs) > 2:
            toc = '<nav class="indice" aria-label="Nesta página"><p>Nesta página</p><ul>%s</ul><a class="indice-topo" href="#principal">Voltar ao topo</a></nav>' % ''.join(
                '<li class="n%d"><a href="#%s">%s</a></li>' % (n, hid, html.escape(t)) for n, t, hid in subs)
        meta.setdefault('nav', 'manual')
        path = 'manual/%s.html' % name
        pages.append((path, page_html(cfg, meta, body + pn, path, 1, sidebar(name), toc, crumbs)))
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
            base = cfg.get('base', '/')     # raiz do site no servidor ("/" no domínio próprio)
            h = h.replace('href="./', 'href="' + base).replace('src="./', 'src="' + base).replace(
                'data-raiz="./"', 'data-raiz="%s"' % base)
        h = troca_urls(h, troca)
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
