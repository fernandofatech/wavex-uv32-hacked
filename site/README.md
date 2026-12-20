# Site da Hacked Edition

Fonte do site publicado em <https://uv32.moretes.com/>. Markdown em `src/`, gerado por um
script em Python sem dependências (`gen.py`). Nada de framework, CDN ou build de JavaScript.

## Estrutura

| Caminho | O que é |
| --- | --- |
| `site.json` | nome, URL, cor de destaque, menu, crédito do rodapé, outros projetos e redes |
| `src/*.md` | páginas soltas (início, instalar, versões, vídeos, créditos, projetos, 404) |
| `src/manual/*.md` | o manual; `group` e `order` no cabeçalho montam a barra lateral |
| `src/img/` | telas (renderizadas pelo emulador do firmware), ícones e imagem de compartilhamento |
| `src/videos.json` | lista dos vídeos (veja abaixo) |
| `static/` | CSS e JavaScript, copiados para a raiz do site |
| `tools/firmware_index.py` | copia os `.bin` das releases para `/firmware/` e escreve `firmware/index.json` |
| `tools/check_links.py` | confere os links, numa pasta ou no site publicado |
| `tools/wiki_sync.py` | gera as páginas do GitHub Wiki a partir do manual (veja abaixo) |
| `static/js/wx-proto.js`, `wx-serial.js` | o protocolo do cabo em JavaScript (GPL-3.0), tradução do `tools/wx.py` |
| `static/js/instalar-uv32.js` | o assistente do navegador |
| `static/js/sat-core.js`, `satelites-uv32.js` | a página de satélites: passagens e imagem SAXB (tradução do `wx.py sat`) e a tela |
| `static/js/vendor/satellite.js/` | SGP4 do satellite.js 7.2.0 (MIT), só os arquivos usados |
| `static/dados/satelites.json`, `tle.json` | catálogo de satélites da página e a cópia dos TLEs (reserva, `tools/tles.py`; o Pages baixa de novo a cada publicação e o `tle.yml` do ramo main pede uma publicação por dia) |
| `tests/sat/`, `gen_sat_fixtures.py` | imagens SAXB feitas pelo `wx.py sat --dry --t0`; `sat.test.mjs` exige os mesmos bytes do JavaScript |
| `tests/` | `gen_fixtures.py` grava as saídas do `wx.py` em `fixtures.json`; `node --test site/tests/wx-proto.test.mjs` confere o JavaScript contra elas |

## Gerar e conferir

```
python3 site/gen.py                       # gera em site/_site
python3 site/tools/check_links.py site/_site --ignora ferramenta/ --ignora media/ --ignora firmware/
python3 site/tests/gen_fixtures.py --check && node --test site/tests/wx-proto.test.mjs
python3 -m http.server -d site/_site 8000
```

O gerador falha se achar o caractere travessão em qualquer página.

Endereços: todos os links e buscas (busca.json, videos.json, firmware/) são relativos, então o site funciona na raiz
do domínio próprio ou numa subpasta. `url` em `site.json` é o endereço público (canônico, Open Graph, sitemap);
a raiz no servidor (usada pela 404, que o GitHub serve em qualquer caminho) sai do caminho de `url`. Enquanto o DNS de
mini.moretes.com e uv32.moretes.com não existe, a chave `enderecos` troca esses domínios pelos endereços github.io em
todo o site (canônico, sitemap, links entre os dois sites) e esconde o link do hub. Com o DNS no ar, apague
`enderecos` do `site.json` e ponha o domínio nas configurações do Pages.

Visual: `static/css/site.css` e `static/js/site.js` são os mesmos nos dois sites da Hacked Edition (UV-5R Mini e
UV-32); só a cor (`accent`, `accent2`, `accent_light`) muda em `site.json`. Fontes Inter e JetBrains Mono em
`static/fonts/` (SIL OFL 1.1, licenças ao lado). Imagens 3D em `src/img/hero/` (AVIF, WebP e JPEG) e as de
compartilhamento por página em `src/img/og/og-<nav>.jpg`. Páginas aceitam no cabeçalho `banner:` (mini, uv32 ou duo),
`kicker:` e `layout: timeline`.

Cabeçalho das páginas:

```
---
title: Título
description: Uma frase para buscadores e para a busca do site.
group: Uso diário      # só no manual
order: 10              # só no manual
nav: versoes           # qual item do menu fica aceso
head: <script ...>     # opcional
---
```

Markdown aceito: títulos com `{#id}`, listas, tabelas, blocos de código, avisos (`> [!AVISO]`, `PERIGO`, `DICA`,
`NOTA`, `TESTE`) e linhas de HTML puro começando com `<`.

## Wiki do GitHub

A [wiki](https://github.com/fernandofatech/wavex-uv32-hacked/wiki) é um espelho gerado do manual: o site continua sendo a fonte
da verdade. `tools/wiki_sync.py` escreve Home (PT, EN-Home, ES-Home), um capítulo do manual por página e idioma
(`Manual-...`, `EN-Manual-...`, `ES-Manual-...`), Instalar, Meu-radio, Status, `_Sidebar` e `_Footer`. Imagens apontam
para o site, links entre capítulos viram páginas da wiki e o resto vai para o endereço do site. Ele confere os links
internos e falha com travessão. Para atualizar depois de mexer no manual:

```
git clone https://github.com/fernandofatech/wavex-uv32-hacked.wiki.git /tmp/wiki
python3 site/tools/wiki_sync.py /tmp/wiki
cd /tmp/wiki && git add -A && git commit -m "wiki: gerada do site" && git push
```

## Idiomas (português, inglês, espanhol)

O português fica na raiz, com os endereços de sempre; inglês em `/en/` e espanhol em `/es/`.

| Caminho | O que é |
| --- | --- |
| `src/en/`, `src/es/` | as mesmas páginas de `src/`, com os mesmos nomes de arquivo (`src/en/manual/teclas.md`...) |
| `strings.json` | textos da interface (menu, busca, botões, avisos, rodapé, mensagens do assistente). O mesmo arquivo nos dois sites |
| `site.json` → `i18n` | descrição, crédito, nota do rodapé, nomes do menu e textos das imagens em `en` e `es` |

Regras para traduzir uma página:

- Links e caminhos iguais aos do português (`instalar.html`, `../img/telas/x.png`, `js/...`). O gerador põe o `../` a mais
  nos arquivos do site (img, js, ferramenta, firmware, media) e deixa os links de página dentro do idioma.
- Mesmos títulos (#, ##, ###), na mesma ordem e no mesmo nível: o gerador dá a cada título traduzido o id do título em
  português na mesma posição, e assim `teclas.html#digitando-texto` funciona nos três idiomas. Se a contagem não bater,
  ele avisa no terminal.
- `order` e `nav` vêm sempre do português; traduza `title`, `description`, `group` e `kicker`.
- Página sem tradução sai em português dentro de `/en/` ou `/es/`, com um aviso, e o gerador lista quais são.
- Texto da tela do rádio fica como aparece no rádio, com a tradução entre parênteses quando ajuda.

Cada página tem `hreflang` para as três versões, `og:locale`, `html lang`, um índice de busca por idioma
(`busca.json`, `en/busca.json`, `es/busca.json`) e um sitemap por idioma (`sitemap-pt.xml`, `sitemap-en.xml`,
`sitemap-es.xml`, reunidos em `sitemap.xml`). O seletor no topo leva para a mesma página (e a mesma seção) no outro
idioma. Se o navegador pede outro idioma e a pessoa ainda não escolheu, aparece uma sugestão embaixo; nunca há
redirecionamento automático. A 404 da raiz manda endereços de `/en/` e `/es/` para a 404 do idioma.

Scripts: `window.HX_T` (gerado de `strings.json` em cada página) tem os textos do idioma. Os assistentes usam `T('chave')`
e buscam `firmware/` e `ferramenta/` a partir da raiz do site (`import.meta.url`), então funcionam em qualquer idioma.
No UV-32, as mensagens que `wx-proto.js` e `wx-serial.js` devolvem em português são traduzidas pela lista `erros` do
`strings.json`, sem mexer no código de protocolo.

### Vídeos em outros idiomas

No `videos.json` (do site ou do ramo `site-media`), título, descrição e capítulos aceitam `{"pt": .., "en": .., "es": ..}`,
`title_en`/`titulo_en` ou `"i18n": {"en": {"title": ..}}`. Legenda e áudio por idioma:

```
"subtitles": {"pt": "01-instalar.pt.vtt", "en": "01-instalar.en.vtt", "es": "01-instalar.es.vtt"},
"audio": {"en": "01-instalar.en.mp4"}
```

Sem essas chaves, a página procura sozinha `01-instalar.<idioma>.vtt` e `01-instalar.<idioma>.mp4` ao lado do arquivo em
português. Com áudio no idioma, ele toca esse; sem, toca o português com a legenda do idioma ligada. O que não existir
cai no português.

## Publicação

O workflow `.github/workflows/pages.yml` roda em todo push no ramo `hacked`, a cada versão publicada e à mão. Ele
roda os testes do protocolo, gera este site na raiz, copia o gravador do WaveX original (`index.html`, `link.html`,
GPL-3.0, sem mudanças) para `/ferramenta/`, baixa o `.bin`, o `studio.json` e o `boot.png` das versões para
`/firmware/<tag>/` (e o pacote de voz, quando a versão tiver) e copia os vídeos do ramo `site-media`.

**Versões.** Tags com prefixo `hx-` (hoje `hx-9.0.1`). O assistente procura em cada versão um `.bin` (o firmware),
um `.json` (o Studio, **sem indicativo**), um `.png` (a imagem de abertura) e, opcional, o pacote de voz em português
(`voz-ptbr.bin`, GPL-3.0, gerado por `hacked/voz.py`), que o assistente oferece no passo 3 e o `firmware_index.py`
marca como `"kind": "voz"`. Arquivos com `stock` no nome ou `.ufw` nunca entram.

## Vídeos: o ramo `site-media`

Vídeos não entram no histórico principal. Eles ficam no ramo órfão `site-media`:

```
site-media/
  README.md
  uv32/tutorial.mp4   uv32/tutorial.jpg   uv32/tutorial.vtt
```

- MP4 H.264 + AAC, até 50 MB cada; capa em JPG; legenda WebVTT em português.
- O nome tem de bater com `src/videos.json` (`mp4`, `poster`, `vtt`, relativos a `media/videos/`).
- Um vídeo cujo arquivo não existe some da página sozinho; sem nenhum, aparece o aviso de "em produção".

Para mandar um vídeo novo:

```
git fetch origin site-media
git worktree add ../site-media site-media
cp instalar.mp4 instalar.jpg instalar.vtt ../site-media/uv32/
cd ../site-media && git add uv32 && git commit -m "video: instalar" && git push origin site-media
```

Depois rode o workflow Pages (ou faça qualquer push em `hacked`).

## Ferramentas no navegador

- **Editor de canais** (`canais.html`): `static/js/canais-core.js` e `canais-ui.js` são iguais nos dois sites; `canais-uv32.js` lê e monta a lista de canais em 0x1F0000 do jeito do `tools/wx.py channels` (`tests/canais-uv32.test.mjs` compara byte a byte com `tests/canais-fixtures.json`, de `python3 site/tests/gen_canais.py`), e `editor-canais-uv32.js` grava pelo `WaveX` de `wx-serial.js`.
- **Repetidoras** (`repetidoras.html`): `static/dados/repetidoras-br.{json,csv}`, gerados por `python3 site/tools/repetidoras.py Estacoes_Radioamador.csv` a partir dos dados abertos da Anatel.
- **Idiomas da hx2**: o passo "Idioma das telas" do assistente baixa `idiomas-hx.lng` de `firmware/<tag>/` (kind `lang` no `firmware/index.json`), confere com `checkLang` (as regras do `wx.py lang`), grava em 0x1F9000 e lê de volta.
- **Testes**: `node --test site/tests/*.test.mjs`.
