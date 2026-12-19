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
| `static/js/wx-proto.js`, `wx-serial.js` | o protocolo do cabo em JavaScript (GPL-3.0), tradução do `tools/wx.py` |
| `static/js/instalar-uv32.js` | o assistente do navegador |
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
