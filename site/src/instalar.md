---
title: Instalar
description: Como instalar o WaveX Hacked Edition no Baofeng UV-32: aviso de que não há volta ao original, backup, gravação pelo navegador ou pelo wx.py, personalização e arquivos da versão.
nav: instalar
banner: uv32
kicker: Instalação
---
# Instalar

> [!PERIGO]
> **Não existe volta ao firmware de fábrica no UV-32.** O rádio não entrega uma cópia do firmware original e não há arquivo da Baofeng para regravar. Depois de gravar, ele fica no WaveX (dá para gravar de novo qualquer versão do WaveX ou da Hacked Edition). Se você pode querer o original de volta, **não grave**. Use por sua conta e risco.

O carregador de atualização do rádio (os primeiros 4 KB) nunca é tocado. Por isso uma gravação interrompida pode simplesmente ser repetida pelo cabo.

## Do que você precisa

- um **Baofeng UV-32** (só esse modelo);
- o **cabo de programação** de dois pinos, tipo Kenwood, com chip CH340 (o mesmo do CHIRP);
- **Chrome ou Edge num computador** (Windows, Mac ou Linux), ou Python 3 com pyserial.

## Dois caminhos

| Caminho | Para quem |
| --- | --- |
| [Pelo navegador](instalar-navegador.html) <span class="selo beta">beta</span> | assistente com backup, gravação e personalização. Nada a instalar |
| [Pelo terminal, com wx.py](#pelo-terminal-com-wx-py) | a ferramenta que já gravou e personalizou o rádio de teste |

## Antes de gravar

1. **Backup.** Se o rádio já está com WaveX 8.5 ou mais novo, copie o chip de memória inteiro (passo 1 do assistente, ou `wx.py backup`). Canais, zonas, repetidoras e Studio ficam nele e não são apagados pela gravação, mas o backup garante.
2. **Firmware de fábrica?** Ele não faz backup. Os canais dele não passam para o WaveX: exporte pelo CHIRP se quiser guardar.
3. Feche o CHIRP e qualquer programa que use a porta. Bateria carregada.

## Gravar

Não precisa de modo especial nem de tecla segurada: com o rádio ligado e o cabo encaixado, a página (ou o `wx.py`) manda o pedido de atualização sem parar. O carregador só atende logo depois que o rádio liga, então, se ele não responder em alguns segundos, **desligue o rádio, espere dois segundos e ligue de novo, normalmente**. A gravação leva uns 15 segundos. Quando o rádio mostrar uma frequência, tire o cabo (com ele encaixado o alto-falante fica mudo).

### Pelo terminal, com wx.py

```
pip install pyserial pillow
python3 tools/wx.py --port PORTA backup backup-uv32.bin        # só com WaveX 8.5+
python3 tools/wx.py --port PORTA flash wavex-uv32-9.0-hacked-edition-hx1.bin
python3 tools/wx.py --port PORTA studio studio.json --call SEUINDICATIVO
python3 tools/wx.py --port PORTA picture boot.png
python3 tools/wx.py --port PORTA voice voz-ptbr.bin             # opcional: voz em português
```

`--listen-only` no `flash` grava um rádio que nunca transmite. A porta é `COM3` ou parecida no Windows, `/dev/cu.usbserial-...` no Mac e `/dev/ttyUSB0` no Linux.

## Depois de gravar

1. O rádio toca o começo da Quinta de Beethoven: três notas curtas e uma longa, V em Morse.
2. Mande o seu indicativo (passo 4 do assistente, ou `wx.py studio --call`).
3. Leia as [teclas](manual/teclas.html) e a [tela inicial](manual/tela-inicial.html).

## Atualizar depois

Grave a versão nova do mesmo jeito, pelo cabo. Canais e Studio continuam. Sem cabo, o [app Link](manual/bluetooth.html) do WaveX atualiza pelo Bluetooth.

## Voltar atrás

Para o firmware da Baofeng: **não dá**. Para o WaveX original, use o [gravador do projeto WaveX](ferramenta/index.html) (em inglês, GPL-3.0, publicado aqui sem mudanças).

## Arquivos da versão {#downloads}

A versão mais nova é a **[hx-9.2.0](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.0)** (hx3, região de radioamador; testada no computador e no emulador, ainda não num rádio), com o pacote de idiomas `idiomas-hx.lng` (`wx.py lang` ou o assistente). A testada num rádio é a [hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1) (hx2). A anterior a ela é a hx-9.0.1; as outras ficam na [página de versões](https://github.com/fernandofatech/wavex-uv32-hacked/releases).

| Arquivo | O que é |
| --- | --- |
| `wavex-uv32-9.0-hacked-edition-hx1.bin` | o firmware (`wx.py flash` ou o assistente) |
| `studio.json` | cores, sons e a segunda linha da abertura, **sem indicativo** (`wx.py studio --call`) |
| `boot.png` | a imagem de abertura (`wx.py picture`) |
| `voz-ptbr.bin` | opcional: a voz em português (`wx.py voice` ou o passo 4 do assistente); ligue em <kbd>OK</kbd> › Settings › Speak |
| `LICENSE` | GPL-3.0 |
| `SHA256SUMS` | somas SHA-256 (`shasum -a 256 -c SHA256SUMS`) |

O código-fonte completo está no [repositório](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked), ramo `hacked`.
