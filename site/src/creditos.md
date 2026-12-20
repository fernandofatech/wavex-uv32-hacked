---
title: Créditos e como contribuir
description: Quem fez o UV-32 Hacked Edition, o WaveX em que ele se apoia, as licenças e como ajudar com testes e relatos.
nav: creditos
banner: duo
kicker: Quem faz
---
# Créditos e como contribuir

## Sobre o autor

A **Hacked Edition** é feita por **Fernando Moretes, PU2TQF**, radioamador e arquiteto de soluções. Ela é uma edição brasileira do WaveX, com a trava de transmissão nas faixas de radioamador (Brasil de fábrica, com escolha de região desde a hx3). Outros projetos dele estão em [Outros projetos](projetos.html).

## O WaveX

Todo o firmware por baixo é o [WaveX](https://github.com/uv32-wavex/wavex-uv32), escrito do zero em C para o Cortex-M0 do UV-32, sem código da Baofeng. Site do projeto: [wavexradio.com](https://wavexradio.com). Agradecimentos aos autores e colaboradores do WaveX.

| Peça | De onde vem | Licença |
| --- | --- | --- |
| Firmware WaveX 9.0 | [uv32-wavex/wavex-uv32](https://github.com/uv32-wavex/wavex-uv32) | GPL-3.0 |
| Gravador web (em `ferramenta/`) e o leitor serial adaptado no assistente | o `index.html` do WaveX | GPL-3.0 |
| Fontes da tela | desenhadas a partir das fontes DejaVu | licença Bitstream Vera / DejaVu |
| Hacked Edition, `tools/wx.py`, este site | Fernando Moretes, PU2TQF | GPL-3.0 |
| Pacote de voz em português (`voz-ptbr.bin`) | Fernando Moretes, PU2TQF, gerado com `hacked/voz.py` | GPL-3.0 |
| Fontes deste site: [Inter](https://github.com/rsms/inter) e [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | The Inter Project Authors; The JetBrains Mono Project Authors | SIL Open Font License 1.1, recortadas para os caracteres usados (textos em [fonts/](fonts/OFL-Inter.txt)) |

O assistente do navegador (`js/wx-proto.js`, `js/wx-serial.js`) é uma tradução para JavaScript do `tools/wx.py` e usa o leitor serial do gravador do WaveX; por isso também é GPL-3.0.

## Licença

**GPL-3.0**: pode usar, estudar, mudar e distribuir, desde que o código-fonte vá junto e com a mesma licença. O texto está no [LICENSE](https://github.com/fernandofatech/wavex-uv32-hacked/blob/hacked/LICENSE) e na versão.

Baofeng é marca do seu dono. Este projeto não tem relação com a Baofeng.

O layout deste site segue o do [UV-5R Mini Hacked Edition](https://mini.moretes.com/), por sua vez inspirado no Ferrite ([ferritefw.dev](https://ferritefw.dev)), sem usar nada dele.

## Como ajudar

**Teste o assistente do navegador** e conte o que aconteceu num [relato no GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues): sistema, navegador, o firmware que estava no rádio, o passo e o registro da página.

**Código.** O repositório é [fernandofatech/wavex-uv32-hacked](https://github.com/fernandofatech/wavex-uv32-hacked), ramo `hacked`. O que serve para todo mundo, não só para o Brasil, vale mandar para o [WaveX](https://github.com/uv32-wavex/wavex-uv32).

**Este site** fica em `site/` no mesmo ramo, gerado por `site/gen.py`.
