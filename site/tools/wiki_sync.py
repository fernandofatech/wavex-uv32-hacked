#!/usr/bin/env python3
"""Gera as páginas do GitHub Wiki a partir do manual do site (só biblioteca padrão do Python 3.9+).

    git clone https://github.com/<repo>.wiki.git /tmp/wiki
    python3 site/tools/wiki_sync.py /tmp/wiki      # apaga os .md da pasta e escreve os novos
    cd /tmp/wiki && git add -A && git commit -m "wiki: gerada do site" && git push

O site (site/src) é a fonte da verdade; a wiki é só um espelho. O que vira página:

    Home, EN-Home, ES-Home              início curto com links para o site, o instalador e as releases
    Manual, Manual-Teclas, ...          um capítulo de site/src/manual por página (EN-..., ES-... nos outros idiomas)
    Instalar, Meu-radio, Status         as páginas soltas que ajudam a instalar
    _Sidebar, _Footer                   barra lateral com os três idiomas e rodapé

Conversão do Markdown do site para o do GitHub: avisos (> [!AVISO]) viram citação com rótulo, {#id} sai dos
títulos, telas (<div class="telas"><figure>...) viram tabela de imagens, selos viram negrito, o formulário
"ajuda para decidir" vira lista e ilustrações em SVG viram link para a página do site. Imagens apontam para o
endereço do site (nada de binário na wiki). Links entre páginas da wiki viram nomes de página (com a âncora que o
GitHub gera para o título); o resto vai para o endereço absoluto do site. No fim confere todos os links internos e
falha se achar o caractere travessão.
"""
import json
import os
import posixpath
import re
import sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SITE)
SRC = os.path.join(SITE, 'src')
CFG = json.load(open(os.path.join(SITE, 'site.json'), encoding='utf-8'))
STR = json.load(open(os.path.join(SITE, 'strings.json'), encoding='utf-8'))
LANGS = list(STR['langs'])                 # o primeiro (pt) fica na raiz
URL = CFG['url'].rstrip('/')
REPO = CFG['repo']
WIKI = 'https://github.com/%s/wiki/' % REPO
SOLTAS = ['instalar', 'meu-radio', 'status']
ASSET_DIRS = ('img', 'js', 'css', 'fonts', 'ferramenta', 'firmware', 'media', 'sim', 'dados')
CALLOUT = ('AVISO', 'PERIGO', 'DICA', 'NOTA', 'TESTE')
TRAVESSAO = '—'

TXT = {
    'gerada': {
        'pt': 'Esta wiki é gerada automaticamente a partir do [site oficial](%s), que é a fonte da verdade. '
              'Correções vão para `site/src/` no repositório; edições feitas aqui somem na próxima geração.',
        'en': 'This wiki is generated automatically from the [official site](%s), which is the source of truth. '
              'Fixes go to `site/src/` in the repository; edits made here are lost on the next run.',
        'es': 'Esta wiki se genera automáticamente a partir del [sitio oficial](%s), que es la fuente de la verdad. '
              'Las correcciones van a `site/src/` en el repositorio; lo editado aquí se pierde en la próxima generación.'},
    'site': {'pt': 'Site oficial', 'en': 'Official site', 'es': 'Sitio oficial'},
    'instalador': {'pt': 'Instalador no navegador', 'en': 'Installer in the browser', 'es': 'Instalador en el navegador'},
    'releases': {'pt': 'Versões e arquivos (releases)', 'en': 'Versions and files (releases)',
                 'es': 'Versiones y archivos (releases)'},
    'idiomas': {'pt': 'Outros idiomas', 'en': 'Other languages', 'es': 'Otros idiomas'},
    'inicio': {'pt': 'Início', 'en': 'Home', 'es': 'Inicio'},
    'mais': {'pt': 'Antes de gravar', 'en': 'Before flashing', 'es': 'Antes de grabar'},
    'figura': {'pt': 'ilustração no site', 'en': 'illustration on the site', 'es': 'ilustración en el sitio'},
    'decide': {'pt': 'A versão interativa está no [site](%s). Resposta para cada combinação:',
               'en': 'The interactive version is on the [site](%s). Answer for each combination:',
               'es': 'La versión interactiva está en el [sitio](%s). Respuesta para cada combinación:'},
    'outra': {'pt': 'Qualquer outra combinação', 'en': 'Any other combination', 'es': 'Cualquier otra combinación'},
}

AVISOS = []          # o que não deu para converter (vai para o terminal)


def S(key, lang):
    e = STR['ui'][key]
    return e.get(lang) or e[LANGS[0]]


def T(key, lang):
    return TXT[key].get(lang) or TXT[key][LANGS[0]]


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


def slug_site(t):
    """O mesmo id que o gen.py dá a um título."""
    t = t.lower().translate(str.maketrans('áàâãäéèêëíìîïóòôõöúùûüçñ', 'aaaaaeeeeiiiiooooouuuucn'))
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[^a-z0-9]+', '-', t).strip('-')
    return t or 'secao'


def slug_github(t):
    """A âncora que o GitHub gera para um título."""
    t = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('`', '').replace('*', '').strip().lower()
    t = re.sub(r'[^\w\- ]', '', t)
    return t.replace(' ', '-')


def titulos(text):
    """[(id do site, âncora do GitHub)] na ordem da página, fora dos blocos de código."""
    out, usados_site, usados_gh, code = [], set(), {}, False
    for ln in text.split('\n'):
        s = ln.strip()
        if s.startswith('```'):
            code = not code
            continue
        m = None if code else re.match(r'^(#{1,4})\s+(.*?)\s*(?:\{#([\w-]+)\})?$', s)
        if not m:
            continue
        hid = m.group(3) or slug_site(m.group(2))
        base, k = hid, 2
        while hid in usados_site:
            hid = '%s-%d' % (base, k); k += 1
        usados_site.add(hid)
        gh = slug_github(m.group(2))
        n = usados_gh.get(gh, 0)
        usados_gh[gh] = n + 1
        out.append((hid, gh if n == 0 else '%s-%d' % (gh, n)))
    return out


# ------------------------------------------------------------------------------------------ páginas
def nome(lang, key):
    if key == 'home':
        base = 'Home'
    elif key.startswith('manual/'):
        n = key[len('manual/'):]
        base = 'Manual' if n == 'index' else 'Manual-' + n[0].upper() + n[1:]
    else:
        base = key[0].upper() + key[1:]
    return base if lang == LANGS[0] else lang.upper() + '-' + base


def le(lang, key):
    """(meta, texto, traduzida) da página no idioma; sem tradução, o português."""
    pt = os.path.join(SRC, key + '.md')
    meta_pt, txt_pt = front(open(pt, encoding='utf-8').read())
    if lang == LANGS[0]:
        return meta_pt, txt_pt, True
    p = os.path.join(SRC, lang, key + '.md')
    if not os.path.exists(p):
        return meta_pt, txt_pt, False
    meta, txt = front(open(p, encoding='utf-8').read())
    for k in ('order', 'nav'):
        if k in meta_pt:
            meta[k] = meta_pt[k]
    return meta, txt, True


def carrega():
    chaves = sorted('manual/' + f[:-3] for f in os.listdir(os.path.join(SRC, 'manual')) if f.endswith('.md'))
    chaves += [k for k in SOLTAS if os.path.exists(os.path.join(SRC, k + '.md'))]
    pags = {}
    for lang in LANGS:
        for key in chaves:
            meta, txt, ok = le(lang, key)
            pags[lang, key] = dict(meta=meta, txt=txt, ok=ok, heads=titulos(txt))
    manual = sorted((k for k in chaves if k.startswith('manual/')),
                    key=lambda k: (float(pags[LANGS[0], k]['meta'].get('order', 99)), k))
    return pags, chaves, manual


class Conversor:
    def __init__(self, pags):
        self.pags = pags

    def ancora(self, lang, key, frag):
        if not frag:
            return ''
        pt = [h[0] for h in self.pags[LANGS[0], key]['heads']]
        alvo = self.pags[lang, key]['heads']
        if frag in pt and len(pt) == len(alvo):
            return '#' + alvo[pt.index(frag)][1]
        for hid, gh in alvo:
            if hid == frag:
                return '#' + gh
        AVISOS.append('âncora #%s não achada em %s' % (frag, nome(lang, key)))
        return ''

    def site_url(self, lang, alvo, frag, barra):
        pre = '' if lang == LANGS[0] or alvo.split('/')[0] in ASSET_DIRS or alvo.endswith('.json') else lang + '/'
        if alvo in ('.', 'index.html'):
            alvo = ''
        return '%s/%s%s%s%s' % (URL, pre, alvo, '/' if barra and alvo else '', '#' + frag if frag else '')

    def url(self, u, lang, key):
        if not u or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', u):
            return u
        if u.startswith('#'):
            return '%s%s%s' % (WIKI, nome(lang, key), self.ancora(lang, key, u[1:]))
        caminho, _, frag = u.partition('#')
        if u.startswith('/'):
            return self.site_url(lang, caminho.lstrip('/'), frag, caminho.endswith('/'))
        alvo = posixpath.normpath(posixpath.join(posixpath.dirname(key), caminho))
        if alvo.endswith('.html') and (lang, alvo[:-5]) in self.pags:
            k = alvo[:-5]
            return '%s%s%s' % (WIKI, nome(lang, k), self.ancora(lang, k, frag))
        if alvo == 'manual' and (lang, 'manual/index') in self.pags:
            return WIKI + nome(lang, 'manual/index')
        return self.site_url(lang, alvo, frag, caminho.endswith('/'))

    def attrs(self, h, lang, key):
        return re.sub(r'\b(href|src)="([^"]*)"',
                      lambda m: '%s="%s"' % (m.group(1), self.url(m.group(2), lang, key)), h)

    def inline(self, s, lang, key):
        partes = re.split(r'(`[^`]*`)', s)
        for i in range(0, len(partes), 2):
            p = partes[i]
            p = re.sub(r'(!?)\[([^\]]*)\]\(([^)\s]+)((?:\s+"[^"]*")?)\)',
                       lambda m: '%s[%s](%s%s)' % (m.group(1), m.group(2), self.url(m.group(3), lang, key), m.group(4)), p)
            p = re.sub(r'<span class="selo[^"]*">(.*?)</span>', r'**\1**', p)
            p = self.attrs(p, lang, key)
            partes[i] = p
        return ''.join(partes)

    def telas(self, figs, lang, key):
        cel = []
        for f in figs:
            src = re.search(r'src="([^"]*)"', f)
            alt = re.search(r'alt="([^"]*)"', f)
            cap = re.search(r'<figcaption>(.*?)</figcaption>', f, flags=re.S)
            cap = cap.group(1).strip() if cap else ''
            if src:
                cel.append('<td align="center"><img src="%s" alt="%s" width="200"><br><sub>%s</sub></td>' % (
                    self.url(src.group(1), lang, key), alt.group(1) if alt else '', cap))
            elif '<svg' in f:
                AVISOS.append('%s: ilustração SVG trocada por link para o site' % nome(lang, key))
                cel.append(('svg', cap))
        out, linha = [], []
        for c in cel:
            if isinstance(c, tuple):
                out.append('*%s* ([%s](%s))' % (c[1], T('figura', lang), self.pagina_site(lang, key)))
                continue
            linha.append(c)
        if linha:
            rows = ['<tr>%s</tr>' % ''.join(linha[i:i + 3]) for i in range(0, len(linha), 3)]
            out.insert(0, '<table>%s</table>' % ''.join(rows))
        return '\n\n'.join(out)

    def pagina_site(self, lang, key):
        return self.site_url(lang, key + '.html', '', False)

    def decide(self, h, lang, key):
        rotulo = {}
        for nm, val, txt in re.findall(r'<input type="radio" name="(\w+)" value="([^"]+)">\s*([^<]*)</label>', h):
            rotulo[nm, val] = txt.strip()
        perguntas = re.findall(r'name="(\w+)"', h)
        ordem = list(dict.fromkeys(perguntas))
        linhas = [T('decide', lang) % self.pagina_site(lang, key), '']
        for r, txt in re.findall(r'<div data-r="([^"]+)" hidden>(.*?)</div>', h, flags=re.S):
            if r == '*':
                lab = T('outra', lang)
            else:
                vals = r.split('|')
                lab = ' + '.join(rotulo.get((ordem[i] if i < len(ordem) else '', v), v) for i, v in enumerate(vals))
            txt = re.sub(r'<strong>(.*?)</strong>', r'**\1**', txt)
            txt = re.sub(r'<a href="([^"]*)">(.*?)</a>', lambda m: '[%s](%s)' % (m.group(2), self.url(m.group(1), lang, key)), txt)
            linhas.append('- **%s**: %s' % (lab, txt.strip()))
        return '\n'.join(linhas)

    def bloco_html(self, h, lang, key):
        if '<form class="decide"' in h:
            return self.decide(h, lang, key)
        figs = re.findall(r'<figure\b.*?</figure>', h, flags=re.S)
        if figs:
            return self.telas(figs, lang, key)
        if 'selos-ci' in h:
            return ' '.join('[![%s](%s)](%s)' % (alt, src, href) for href, src, alt in re.findall(
                r'<a href="([^"]*)"><img src="([^"]*)" alt="([^"]*)"', h))
        AVISOS.append('%s: HTML mantido como está: %s' % (nome(lang, key), h.strip()[:80]))
        return self.attrs(h, lang, key)

    def converte(self, lang, key):
        lines = self.pags[lang, key]['txt'].split('\n')
        out, i, code = [], 0, False
        while i < len(lines):
            ln = lines[i]
            s = ln.strip()
            if s.startswith('```'):
                code = not code
                out.append(ln); i += 1; continue
            if code:
                out.append(ln); i += 1; continue
            m = re.match(r'^(#{1,4})\s+(.*?)\s*(?:\{#[\w-]+\})?$', s)
            if m:
                out.append('%s %s' % (m.group(1), self.inline(m.group(2), lang, key))); i += 1; continue
            m = re.match(r'^>\s*\[!(\w+)\]\s*(.*)$', s)
            if m and m.group(1).upper() in CALLOUT:
                lab = S('c_' + m.group(1).upper(), lang)
                out.append('> **%s:** %s' % (lab, self.inline(m.group(2), lang, key)) if m.group(2) else '> **%s**\n>' % lab)
                i += 1; continue
            if s.startswith('<') and not re.match(r'<(kbd|code|b|strong|em|i|small|mark|span|a)\b', s):
                bloco = []
                while i < len(lines) and lines[i].strip():
                    bloco.append(lines[i]); i += 1
                out.append(self.bloco_html('\n'.join(bloco), lang, key))
                continue
            out.append(self.inline(ln, lang, key)); i += 1
        return '\n'.join(out).strip() + '\n'


# ------------------------------------------------------------------------------------------ geração
def licenca():
    """(nome curto da licença, arquivo) lidos do LICENSE do repositório."""
    for arq in ('LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING'):
        try:
            t = open(os.path.join(ROOT, arq), encoding='utf-8').read(4000)
        except OSError:
            continue
        if 'GNU GENERAL PUBLIC LICENSE' in t:
            return ('GPL-3.0' if 'Version 3' in t else 'GPL'), arq
        if 'MIT' in t:
            return ('MIT com Commons Clause' if 'Commons Clause' in t else 'MIT'), arq
        return '', arq
    return '', 'LICENSE'


def grupos(pags, manual, lang):
    g, ordem = {}, []
    for k in manual:
        grp = pags[lang, k]['meta'].get('group', S('manual', lang))
        if grp not in g:
            g[grp] = []; ordem.append(grp)
        g[grp].append(k)
    return [(grp, g[grp]) for grp in ordem]


def link(pags, lang, key):
    return '[%s](%s%s)' % (pags[lang, key]['meta'].get('title', key), WIKI, nome(lang, key))


def home(pags, manual, lang):
    desc = CFG['description'] if lang == LANGS[0] else CFG.get('i18n', {}).get(lang, {}).get('description', CFG['description'])
    pre = '' if lang == LANGS[0] else lang + '/'
    outros = ' · '.join('[%s](%s%s)' % (STR['langs'][l]['nome'], WIKI, nome(l, 'home')) for l in LANGS if l != lang)
    h = ['> ' + T('gerada', lang) % (URL + '/' + pre), '', '# ' + CFG['name'], '', desc, '',
         '- %s: <%s/%s>' % (T('site', lang), URL, pre),
         '- %s: <%s/%sinstalar-navegador.html>' % (T('instalador', lang), URL, pre),
         '- %s: <https://github.com/%s/releases>' % (T('releases', lang), REPO),
         '- %s: %s' % (T('idiomas', lang), outros), '']
    soltas = [k for k in SOLTAS if (lang, k) in pags]
    if soltas:
        h += ['## ' + T('mais', lang), ''] + ['- ' + link(pags, lang, k) for k in soltas] + ['']
    h += ['## ' + S('manual', lang), '']
    for grp, ks in grupos(pags, manual, lang):
        h.append('- **%s**: %s' % (grp, ', '.join(link(pags, lang, k) for k in ks)))
    return '\n'.join(h) + '\n'


def sidebar(pags, manual):
    h = []
    for lang in LANGS:
        h += ['<details%s><summary><b>%s</b></summary>' % (' open' if lang == LANGS[0] else '', STR['langs'][lang]['nome']), '',
              '- [%s](%s%s)' % (T('inicio', lang), WIKI, nome(lang, 'home'))]
        h += ['- ' + link(pags, lang, k) for k in SOLTAS if (lang, k) in pags]
        for grp, ks in grupos(pags, manual, lang):
            h.append('- **%s**' % grp)
            h += ['  - ' + link(pags, lang, k) for k in ks]
        h += ['', '</details>', '']
    return '\n'.join(h)


def footer():
    lic, arq = licenca()
    return 'Site oficial: [%s](%s/) · Hacked Edition por PU2TQF · Código %sveja [%s](https://github.com/%s/blob/HEAD/%s)\n' % (
        URL.split('//', 1)[1], URL, lic + ', ' if lic else '', arq, REPO, arq)


def gera(dest):
    pags, chaves, manual = carrega()
    conv = Conversor(pags)
    saida = {}
    for lang in LANGS:
        saida[nome(lang, 'home')] = home(pags, manual, lang)
        for key in chaves:
            p = pags[lang, key]
            corpo = conv.converte(lang, key)
            topo = '' if p['ok'] else '> **%s**\n\n' % S('untranslated', lang)
            pe = ''
            if key in manual:
                k = manual.index(key)
                nav = []
                if k:
                    nav.append('%s: %s' % (S('prev', lang), link(pags, lang, manual[k - 1])))
                if k + 1 < len(manual):
                    nav.append('%s: %s' % (S('next', lang), link(pags, lang, manual[k + 1])))
                pe = '\n---\n\n' + ' · '.join(nav) + '\n'
            saida[nome(lang, key)] = topo + corpo + pe
    saida['_Sidebar'] = sidebar(pags, manual)
    saida['_Footer'] = footer()

    erros = []
    for n, t in saida.items():
        if TRAVESSAO in t:
            erros.append('travessão em %s' % n)
        for alvo, frag in re.findall(re.escape(WIKI) + r'([\w.-]+)(?:#([^)\s"]+))?', t):
            if alvo not in saida:
                erros.append('%s: link para página inexistente %s' % (n, alvo))
            elif frag:
                ancs = set(slug_github(m) for m in re.findall(r'^#{1,4}\s+(.*)$', saida[alvo], flags=re.M))
                heads = titulos(saida[alvo])
                if frag not in {gh for _, gh in heads} and frag not in ancs:
                    erros.append('%s: âncora #%s não existe em %s' % (n, frag, alvo))
    if erros:
        sys.exit('\n'.join(erros))

    for f in os.listdir(dest):
        if f.endswith('.md'):
            os.remove(os.path.join(dest, f))
    for n, t in saida.items():
        with open(os.path.join(dest, n + '.md'), 'w', encoding='utf-8') as fh:
            fh.write(t)
    for a in dict.fromkeys(AVISOS):
        print('aviso:', a)
    cont = {l: sum(1 for n in saida if (n.startswith(l.upper() + '-') if l != LANGS[0] else
                                        not re.match(r'^(%s)-|^_' % '|'.join(x.upper() for x in LANGS[1:]), n)))
            for l in LANGS}
    print('%d páginas em %s (%s)' % (len(saida), dest, ', '.join('%s %d' % kv for kv in cont.items())))


if __name__ == '__main__':
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    gera(sys.argv[1])
