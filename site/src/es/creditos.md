---
title: Créditos y cómo contribuir
description: Quién hizo el UV-32 Hacked Edition, el WaveX en el que se apoya, las licencias y cómo ayudar con pruebas y reportes.
nav: creditos
banner: duo
kicker: Quién lo hace
---
# Créditos y cómo contribuir

## Sobre el autor

La **Hacked Edition** la hace **Fernando Moretes, PU2TQF**, radioaficionado y arquitecto de soluciones. Es una edición brasileña de WaveX, con el bloqueo de transmisión en las bandas de radioaficionado de Brasil. Otros proyectos suyos están en [Otros proyectos](projetos.html).

## El WaveX

Todo el firmware de base es [WaveX](https://github.com/uv32-wavex/wavex-uv32), escrito desde cero en C para el Cortex-M0 del UV-32, sin código de Baofeng. Sitio del proyecto: [wavexradio.com](https://wavexradio.com). Agradecimientos a los autores y colaboradores de WaveX.

| Pieza | De dónde viene | Licencia |
| --- | --- | --- |
| Firmware WaveX 9.0 | [uv32-wavex/wavex-uv32](https://github.com/uv32-wavex/wavex-uv32) | GPL-3.0 |
| Grabador web (en `ferramenta/`) y el lector serial adaptado en el asistente | el `index.html` de WaveX | GPL-3.0 |
| Fuentes de la pantalla | dibujadas a partir de las fuentes DejaVu | licencia Bitstream Vera / DejaVu |
| Hacked Edition, `tools/wx.py`, este sitio | Fernando Moretes, PU2TQF | GPL-3.0 |
| Paquete de voz en portugués (`voz-ptbr.bin`) | Fernando Moretes, PU2TQF, generado con `hacked/voz.py` | GPL-3.0 |
| Fuentes de este sitio: [Inter](https://github.com/rsms/inter) y [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | The Inter Project Authors; The JetBrains Mono Project Authors | SIL Open Font License 1.1, recortadas a los caracteres usados (textos en [fonts/](fonts/OFL-Inter.txt)) |

El asistente del navegador (`js/wx-proto.js`, `js/wx-serial.js`) es una traducción a JavaScript de `tools/wx.py` y usa el lector serial del grabador de WaveX; por eso también es GPL-3.0.

## Licencia

**GPL-3.0**: puede usarlo, estudiarlo, modificarlo y distribuirlo, siempre que el código fuente vaya junto y con la misma licencia. El texto está en el [LICENSE](https://github.com/fernandofatech/wavex-uv32-hacked/blob/hacked/LICENSE) y en la versión.

Baofeng es marca de su dueño. Este proyecto no tiene relación con Baofeng.

El diseño de este sitio sigue el del [UV-5R Mini Hacked Edition](https://mini.moretes.com/), a su vez inspirado en Ferrite ([ferritefw.dev](https://ferritefw.dev)), sin usar nada de él.

## Cómo ayudar

**Pruebe el asistente del navegador** y cuente qué pasó en un [reporte en GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues): sistema, navegador, el firmware que estaba en el radio, el paso y el registro de la página.

**Código.** El repositorio es [fernandofatech/wavex-uv32-hacked](https://github.com/fernandofatech/wavex-uv32-hacked), rama `hacked`. Lo que sirve para todo el mundo, no solo para Brasil, vale la pena enviarlo a [WaveX](https://github.com/uv32-wavex/wavex-uv32).

**Este sitio** está en `site/` en la misma rama, generado por `site/gen.py`.
