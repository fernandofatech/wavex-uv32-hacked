---
title: Instalar
description: Cómo instalar WaveX Hacked Edition en el Baofeng UV-32: aviso de que no hay vuelta al original, respaldo, grabación desde el navegador o con wx.py, personalización y archivos de la versión.
nav: instalar
banner: uv32
kicker: Instalación
---
# Instalar

> [!PERIGO]
> **En el UV-32 no hay vuelta al firmware de fábrica.** El radio no entrega una copia del firmware original y no existe un archivo de Baofeng para volver a grabar. Después de grabar, queda en WaveX (se puede grabar de nuevo cualquier versión de WaveX o de la Hacked Edition). Si es posible que quiera volver al original, **no grabe**. Úselo bajo su propio riesgo.

El cargador de actualización del radio (los primeros 4 KB) nunca se toca. Por eso una grabación interrumpida simplemente se puede repetir por el cable.

La transmisión queda bloqueada en las bandas de radioaficionado de Brasil, 144-148 y 430-440 MHz. ¿Fuera de Brasil? El bloqueo es el mismo en todas partes: usted es responsable de cumplir las reglas de su país y los privilegios de su licencia.

## Qué necesita

- un **Baofeng UV-32** (solo ese modelo);
- el **cable de programación** de dos pines, tipo Kenwood, con chip CH340 (el mismo de CHIRP);
- **Chrome o Edge en una computadora** (Windows, Mac o Linux), o Python 3 con pyserial.

## Dos caminos

| Camino | Para quién |
| --- | --- |
| [Desde el navegador](instalar-navegador.html) <span class="selo beta">beta</span> | asistente con respaldo, grabación y personalización. Nada que instalar |
| [Desde la terminal, con wx.py](#pelo-terminal-com-wx-py) | la herramienta que ya grabó y personalizó el radio de prueba |

## Antes de grabar

1. **Respaldo.** Si el radio ya tiene WaveX 8.5 o más reciente, copie el chip de memoria completo (paso 1 del asistente, o `wx.py backup`). Canales, zonas, repetidoras y Studio están en él y la grabación no los borra, pero el respaldo lo garantiza.
2. **¿Firmware de fábrica?** Ese no hace respaldo. Sus canales no pasan a WaveX: expórtelos con CHIRP si quiere guardarlos.
3. Cierre CHIRP y cualquier programa que use el puerto. Batería cargada.

## Grabar

No hace falta un modo especial ni mantener una tecla presionada: con el radio encendido y el cable conectado, la página (o `wx.py`) envía la solicitud de actualización sin parar. El cargador solo responde justo después de que el radio enciende, así que, si no responde en algunos segundos, **apague el radio, espere dos segundos y enciéndalo de nuevo, normalmente**. La grabación tarda unos 15 segundos. Cuando el radio muestre una frecuencia, quite el cable (con él conectado el altavoz queda mudo).

### Desde la terminal, con wx.py

```
pip install pyserial pillow
python3 tools/wx.py --port PORTA backup backup-uv32.bin        # só com WaveX 8.5+
python3 tools/wx.py --port PORTA flash wavex-uv32-9.0-hacked-edition-hx1.bin
python3 tools/wx.py --port PORTA studio studio.json --call SEUINDICATIVO
python3 tools/wx.py --port PORTA picture boot.png
python3 tools/wx.py --port PORTA voice voz-ptbr.bin             # opcional: voz em português
```

`--listen-only` en `flash` graba un radio que nunca transmite. `PORTA` es el puerto: `COM3` o parecido en Windows, `/dev/cu.usbserial-...` en Mac y `/dev/ttyUSB0` en Linux. Cambie `SEUINDICATIVO` por su indicativo.

## Después de grabar

1. El radio toca el comienzo de la Quinta de Beethoven: tres notas cortas y una larga, V en Morse.
2. Envíe su indicativo (paso 4 del asistente, o `wx.py studio --call`).
3. Lea las [teclas](manual/teclas.html) y la [pantalla de inicio](manual/tela-inicial.html).

## Actualizar después

Grabe la versión nueva de la misma forma, por el cable. Canales y Studio se mantienen. Sin cable, el [app Link](manual/bluetooth.html) de WaveX actualiza por Bluetooth.

## Volver atrás

Al firmware de Baofeng: **no se puede**. Para el WaveX original, use el [grabador del proyecto WaveX](ferramenta/index.html) (en inglés, GPL-3.0, publicado aquí sin cambios).

## Archivos de la versión {#downloads}

La versión más nueva es la **[hx-9.2.0](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.0)** (hx3, región de radioaficionado; probada en el ordenador y en el emulador, aún no en un radio), con el paquete de idiomas `idiomas-hx.lng` (`wx.py lang` o el asistente). La probada en un radio es la [hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1) (hx2). Antes de ella, la hx-9.0.1; las demás están en la [página de versiones](https://github.com/fernandofatech/wavex-uv32-hacked/releases).

| Archivo | Qué es |
| --- | --- |
| `wavex-uv32-9.0-hacked-edition-hx1.bin` | el firmware (`wx.py flash` o el asistente) |
| `studio.json` | colores, sonidos y la segunda línea de la imagen de inicio, **sin indicativo** (`wx.py studio --call`) |
| `boot.png` | la imagen de inicio (`wx.py picture`) |
| `voz-ptbr.bin` | opcional: la voz en portugués (`wx.py voice` o el paso 4 del asistente); actívela en <kbd>OK</kbd> › Settings › Speak |
| `LICENSE` | GPL-3.0 |
| `SHA256SUMS` | sumas SHA-256 (`shasum -a 256 -c SHA256SUMS`) |

El código fuente completo está en el [repositorio](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked), rama `hacked`.
