---
title: Computador e Studio
description: Cabo, backup do chip de memória, lista de canais, repetidoras, Studio (indicativo, cores, sons) e imagem de abertura do UV-32 Hacked Edition, pelo navegador ou pelo wx.py.
group: Recursos
order: 23
---
# Computador e Studio

Tudo vai pelo **cabo de programação** de dois pinos (o tipo Kenwood, o mesmo do CHIRP, chip CH340), com o rádio **ligado normalmente, na tela inicial**. A partir do WaveX 8.5 o rádio responde sozinho. O alto-falante fica mudo enquanto o cabo está encaixado. Feche o CHIRP antes.

## Pelo navegador

O [assistente de instalação](../instalar-navegador.html) (Chrome ou Edge no computador) faz backup, grava o firmware e personaliza o indicativo e a imagem de abertura. Nada sai do seu computador.

As páginas do projeto WaveX também funcionam com a Hacked Edition, porque o protocolo do cabo é o mesmo: [My radio](https://wavexradio.com/radio) (canais, registro, backup), [editor de canais](https://wavexradio.com/channels), [Repeaters](https://wavexradio.com/repeaters), [Satellites](https://wavexradio.com/satellites) e [Studio](https://wavexradio.com/studio). Elas são do projeto original, em inglês.

## Pelo terminal: tools/wx.py

O repositório traz o `tools/wx.py` (Python 3 e pyserial; `picture` precisa do Pillow).

| Comando | Para quê |
| --- | --- |
| `wx.py --port PORTA info` | versão, chip, o que está em cada área da memória |
| `wx.py --port PORTA backup backup.bin` | cópia inteira do chip de memória (2 MB) |
| `wx.py --port PORTA flash firmware.bin` | grava o firmware pelo carregador (veja [Instalar](../instalar.html)) |
| `wx.py --port PORTA channels canais.csv --zones "A,B"` | lista de canais (CSV do CHIRP) com zonas |
| `wx.py --port PORTA studio studio.json --call SEUINDICATIVO` | Studio: indicativo, segunda linha, cores, música de abertura, roger |
| `wx.py --port PORTA picture boot.png` | imagem de abertura (240 × 320) |
| `wx.py --port PORTA theme 5` | escolhe o tema (5 = Studio) |
| `wx.py --port PORTA sat satelites.json` | passagens de satélite |
| `wx.py --port PORTA repeaters repetidoras.csv` | lista de repetidoras (call, rx, tx, tone, lat, lon) |

No Windows a porta é `COM3` ou parecida; no Mac, `/dev/cu.usbserial-...`; no Linux, `/dev/ttyUSB0`.

## Studio

O Studio é um bloco pequeno no chip de memória com:

- o **seu indicativo** (até 11 letras) e uma **segunda linha** (até 23), na tela de abertura e no painel da tela inicial;
- as **18 cores** do tema;
- a **música de abertura** (até 16 notas), o **roger** (até 8) e o **toque** de mensagem (até 8);
- o lembrete de identificação a cada tantos minutos;
- o que fazem as duas teclas laterais.

O `studio.json` da versão vem **sem indicativo**: cada um grava o seu. Ele fica só no seu rádio.

## Imagem de abertura

Uma imagem 240 × 320 em RGB565, mostrada ao ligar. A da versão (`boot.png`) mostra o nome da edição, a música de Beethoven (V em Morse) e as faixas. Você pode mandar a sua.

<figure><img class="tela" src="../img/telas/abertura.png" alt="Imagem de abertura: UV-32, HX Hacked Edition, V em Morse, apps e faixas de TX 144-148 e 430-440 MHz" width="240"><figcaption>A imagem de abertura da Hacked Edition</figcaption></figure>
