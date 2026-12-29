---
title: Estado de las pruebas
description: Lo que se probó en un UV-32 de verdad en la Hacked Edition, lo que sigue en beta y el estado del CI.
nav: versoes
banner: duo
kicker: Transparencia
---
# Estado de las pruebas

Lo que cada versión ya pasó. "En un radio" quiere decir un UV-32 grabado por el cable con `tools/wx.py`.

| Versión | Base | Cómo se probó |
| --- | --- | --- |
| hx4 (hx-9.2.2) | WaveX 9.0 | <span class="selo ok">sí, en un radio</span> |
| hx3 (hx-9.2.1) | WaveX 9.0 | <span class="selo ok">sí, en un radio</span> |
| hx2 (hx-9.1.1) | WaveX 9.0 | <span class="selo ok">sí, en un radio</span> |
| hx1 (hx-9.0.1) | WaveX 9.0 | <span class="selo ok">sí, en un radio</span> |

## Herramientas del sitio {#ferramentas}

| Herramienta | Estado |
| --- | --- |
| Asistente desde el navegador (copia, instalar, voz, Studio) | <span class="selo ok">probado en un radio</span> |
| Editor de canales: leer, editar, exportar | probado en el ordenador (pruebas en Node contra `wx.py`) |
| Editor de canales: grabar en el radio | <span class="selo ok">probado en un radio</span> (el mismo camino de `wx.py channels`) |
| Satélites: calcular y grabar en el radio | <span class="selo ok">probado en un radio</span> (la imagen de la página, grabada con la misma rutina, leída idéntica) |

## CI {#ci}

Cada envío a la rama `hacked` compila el firmware y publica el sitio. Los sellos de abajo vienen directo de GitHub Actions.

<div class="selos-ci"><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml/badge.svg?branch=hacked" alt="Build" width="120" height="20" loading="lazy"></a><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml/badge.svg?branch=hacked" alt="Pages" width="120" height="20" loading="lazy"></a></div>

¿Encontraste un problema? Abre un [issue](https://github.com/fernandofatech/wavex-uv32-hacked/issues) con la versión que aparece en Settings.
