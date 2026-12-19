---
title: Computadora y Studio
description: Cable, respaldo del chip de memoria, lista de canales, repetidoras, Studio (indicativo, colores, sonidos) e imagen de inicio del UV-32 Hacked Edition, desde el navegador o con wx.py.
group: Funciones
order: 23
---
# Computadora y Studio

Todo va por el **cable de programación** de dos pines (el tipo Kenwood, el mismo de CHIRP, chip CH340), con el radio **encendido normalmente, en la pantalla de inicio**. A partir de WaveX 8.5 el radio responde solo. El altavoz queda mudo mientras el cable está conectado. Cierre CHIRP antes.

## Desde el navegador

El [asistente de instalación](../instalar-navegador.html) (Chrome o Edge en la computadora) hace el respaldo, graba el firmware y personaliza el indicativo y la imagen de inicio. Nada sale de su computadora.

Las páginas del proyecto WaveX también funcionan con la Hacked Edition, porque el protocolo del cable es el mismo: [My radio](https://wavexradio.com/radio) (canales, registro, respaldo), [editor de canales](https://wavexradio.com/channels), [Repeaters](https://wavexradio.com/repeaters), [Satellites](https://wavexradio.com/satellites) y [Studio](https://wavexradio.com/studio). Son del proyecto original, en inglés.

## Desde la terminal: tools/wx.py

El repositorio trae `tools/wx.py` (Python 3 y pyserial; `picture` necesita Pillow).

| Comando | Para qué |
| --- | --- |
| `wx.py --port PORTA info` | versión, chip, qué hay en cada área de la memoria |
| `wx.py --port PORTA backup backup.bin` | copia completa del chip de memoria (2 MB) |
| `wx.py --port PORTA flash firmware.bin` | graba el firmware por el cargador (vea [Instalar](../instalar.html)) |
| `wx.py --port PORTA channels canais.csv --zones "A,B"` | lista de canales (CSV de CHIRP) con zonas |
| `wx.py --port PORTA studio studio.json --call SEUINDICATIVO` | Studio: indicativo, segunda línea, colores, música de inicio, roger |
| `wx.py --port PORTA picture boot.png` | imagen de inicio (240 × 320) |
| `wx.py --port PORTA theme 5` | elige el tema (5 = Studio) |
| `wx.py --port PORTA sat satelites.json` | pases de satélite |
| `wx.py --port PORTA repeaters repetidoras.csv` | lista de repetidoras (call, rx, tx, tone, lat, lon) |

`PORTA` es el puerto: en Windows es `COM3` o parecido; en Mac, `/dev/cu.usbserial-...`; en Linux, `/dev/ttyUSB0`. `SEUINDICATIVO` es su indicativo.

## Studio

El Studio es un bloque pequeño en el chip de memoria con:

- **su indicativo** (hasta 11 letras) y una **segunda línea** (hasta 23), en la pantalla de inicio y en el panel de la pantalla de inicio;
- los **18 colores** del tema;
- la **música de inicio** (hasta 16 notas), el **roger** (hasta 8) y el **tono** de mensaje (hasta 8);
- el recordatorio de identificación cada tantos minutos;
- lo que hacen las dos teclas laterales.

El `studio.json` de la versión viene **sin indicativo**: cada quien graba el suyo. Queda solo en su radio.

## Imagen de inicio

Una imagen de 240 × 320 en RGB565, que se muestra al encender. La de la versión (`boot.png`) muestra el nombre de la edición, la música de Beethoven (V en Morse) y las bandas. Usted puede enviar la suya.

<figure><img class="tela" src="../img/telas/abertura.png" alt="Imagen de inicio: UV-32, HX Hacked Edition, V en Morse, apps y bandas de TX 144-148 y 430-440 MHz" width="240"><figcaption>La imagen de inicio de la Hacked Edition</figcaption></figure>
