---
title: Versiones
description: Historial del UV-32 Hacked Edition sobre WaveX 9.0, con lo que cambió en cada etapa y lo que se probó en un radio.
nav: versoes
banner: duo
kicker: Historial
layout: timeline
---
# Versiones

Los archivos están en la [página de versiones de GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/releases). El código está en la rama [`hacked`](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked); la rama `main` es el WaveX 9.0 original.

| Versión | Fecha | Base | ¿Probada en un radio? |
| --- | --- | --- | --- |
| [hx4 (hx-9.2.2)](#hx4) | 28/12/2026 | WaveX 9.0 | <span class="selo ok">probada en un radio</span> |
| [hx3 (hx-9.2.1)](#hx3) | 21/12/2026 | WaveX 9.0 | <span class="selo ok">probada en un radio</span> |
| [hx2 (hx-9.1.1)](#hx2) | 19/12/2026 | WaveX 9.0 | <span class="selo ok">probado en un radio</span> |
| [hx1 (hx-9.0.1)](#hx1) | 19/12/2026 | WaveX 9.0 | <span class="selo ok">sí, por el cable con wx.py</span>; instalación desde el navegador <span class="selo beta">beta</span> |

## hx4: dual watch y DTMF {#hx4}

Correcciones de WaveX 9.3 traídas a la Hacked Edition. El formato de la configuración no cambia: puedes volver a la hx-9.2.1 sin perder nada.

- **Dual watch:** después de oír el otro lado, la radio vuelve sola al lado que elegiste. El ruido ya no cambia de lado.
- **DTMF:** los dígitos solo aparecen con señal de verdad, no con ruido.
- **Archivo:** `wavex-uv32-9.0-hacked-edition-hx4.bin`, en la [versión hx-9.2.2](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.2). El paquete `idiomas-hx.lng` es el mismo.

**Probada en un UV-32 real** por el cable: las 21 apps, VFO, canales, zonas, escaneo, dual y FM, con canales y zonas iguales antes y después. El bloqueo de cada región pasó en el emulador y ninguna prueba transmitió. Falta oír en el aire la vuelta del dual watch con dos estaciones.

## hx3: región de radioaficionado {#hx3}

Probada en el ordenador, en el emulador (`tools/hxemu.py`, que ejecuta el propio firmware) y **en un UV-32 real** (todas las apps, VFO, canales, barrido, dual, FM y las cuatro regiones grabadas y leídas de la página de ajustes del radio). Ninguna prueba transmitió: el bloqueo de cada región se comprobó en el emulador. Lo demás es igual a la hx2.

- **Región** (<kbd>OK</kbd> › Settings, página 9): Brasil (por defecto, 144-148 y 430-440 MHz), UIT R1 (144-146 y 430-440), UIT R2 (144-148, 222-225 y 420-450) y UIT R3 (144-148 y 430-440).
- El bloqueo no se quita: el TX sigue solo en bandas de radioaficionado, solo cambia la tabla. La recepción sigue libre.
- Cambiarla pide confirmación: la línea de abajo muestra **Opere solo segun su licencia** y solo <kbd>OK</kbd> graba.
- La pantalla de TX rechazado dice **TX solo en: bandas de Region**.
- Archivos: `wavex-uv32-9.0-hacked-edition-hx3.bin` y el paquete `idiomas-hx.lng` nuevo, en la [versión hx-9.2.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.1).

La **hx-9.2.1** (21/12/2026) corrige la hx-9.2.0 (20/12/2026): elegir una región y salir sin <kbd>OK</kbd> por un dígito o por <kbd>BACK</kbd> dejaba la fila Región mostrando la elección no grabada cuando volvía la página 9. No se grababa nada y el bloqueo seguía la región correcta, pero la pantalla confundía. El paquete de idiomas es el mismo.

Detalles en [Transmitir](manual/transmitir.html#regiao).

## hx2: tres idiomas y pantalla de transmisión {#hx2}

Probada en el ordenador, en un emulador que ejecuta el propio firmware y **en un UV-32 real** (todas las apps, VFO, canales, zonas, barrido y FM).

- **Portugués, inglés y español** en <kbd>OK</kbd> › Settings, página 9, Idioma. Las palabras van en el paquete `idiomas-hx.lng` (13 KB, en 0x1F9000); sin él el radio muestra inglés. El asistente envía el paquete justo después de grabar.
- **Medidor de 20 bloques** con el pico de los últimos 2 s en amarillo.
- **Pantalla de transmisión** (al aire, frecuencia de TX con el desplazamiento, límite de 3:00) y **TX rechazado con el motivo**.
- **Barra de pistas** y **Settings por número** (cada dígito es una página).
- Ninguna tecla cambió de función. El bloqueo de TX, la voz apagada y el firmware sin indicativo siguen iguales.

La **hx-9.1.1** (19/12/2026) trae el mismo firmware de la hx-9.1.0, byte a byte, con el paquete de idiomas revisado: palabras que salían cortadas o sin acento en la pantalla (Canai, Botao) y restos en inglés en el español (TX low). Probada solo en el emulador. Si ya grabó la hx-9.1.0, basta con enviar el `idiomas-hx.lng` nuevo.

Todo en [Novedades de la hx2](manual/novidades-hx2.html). Archivos: `wavex-uv32-9.0-hacked-edition-hx2.bin` e `idiomas-hx.lng`, en la [versión hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1).

## hx1: primera versión pública {#hx1}

Todo lo que reúne la Hacked Edition, del 16 al 19 de diciembre de 2026:

### Bandas y transmisión

- Transmisión solo en las bandas de radioaficionado de Brasil que el radio cubre: **144-148** y **430-440 MHz**. Aviación, marina, servicios, PMR, FRS y GMRS son solo recepción. ¿Fuera de Brasil? El bloqueo es el mismo en todas partes: usted es responsable de cumplir las reglas de su país y los privilegios de su licencia.
- App **Bands** (en lugar de Flappy): 2 m, 70 cm, segmentos de satélite, aviación, aviación militar, marina, PMR446, FRS, radiosondas, satélites meteorológicos, servicios VHF y UHF, con modo y paso.
- **Sweep** recorre la misma tabla brasileña; Settings › Scan elige All, Ham, Air, Marine, Walkie, Service u Other.

### Aspecto visual

- Tema oscuro con un acento azul, barras de título con una línea fina.
- **Lista de apps** en cuatro grupos de seis (Radio, Sky &amp; map, Signals, Tools), con ícono, nombre y descripción. GPS y Settings no se pueden ocultar.
- **Barra de estado**: reloj de 24 h, GPS con satélites, Bluetooth, VOX, señal en palabras con cuatro barras y batería en porcentaje (verde, amarilla por debajo de 35 %, roja por debajo de 20 %).
- **Panel de la pantalla de inicio**: franja con TX ok o RX only, el otro lado, hora UTC y satélites, próximo pase e historial de la señal de 14 segundos.
- **Satélites** con mapa del cielo (norte arriba, horizonte y 45 grados).
- Inicio con la Quinta de Beethoven (V en Morse), dos veces; roger en K.

### Apps nuevas

- **CW**: práctica de Morse con marcador; <kbd>P1</kbd> envía DE y el indicativo, <kbd>P2</kbd> un CQ, en MCW, dentro de las bandas.
- **Pager**: receptor POCSAG.
- **SOS**: baliza de emergencia por APRS cada minuto, solo se arma con <kbd>OK</kbd>.
- **Hunt** con pitido de cacería del zorro (solo con el squelch abierto) y 3 veces más rápido (32 ms por vuelta en lugar de 104 ms).
- Salieron Tetris, Pac-Man, Snake y Flappy, para que todo quepa.

### Correcciones

- Radio FM: después de una voz, un pitido o un tono, la música quedaba muda; ahora vuelve.
- Búsqueda de FM: la frecuencia vecina a 100 kHz de una estación fuerte ya no cuenta como estación.
- Los indicadores A y B de la pantalla de inicio aparecían del mismo color que su fondo (invisibles).

### Neutro y con crédito

- El firmware no trae el indicativo de nadie. El `studio.json` viene sin indicativo; la segunda línea (`WaveX 9.0 HX`) ocupa su lugar en la pantalla de inicio.
- El final de Settings muestra `WaveX 9.0 HX por PU2TQF`.
- Voz en portugués preparada, pero desactivada por defecto y sin el paquete de voz en la versión.

### Herramientas

- `tools/wx.py`: graba por el cargador (ignorando el eco del cable K-plug) y habla el enlace de WaveX: info, respaldo del chip, canales con zonas, Studio, imagen, tema, satélites y repetidoras.
- Canal de prueba por el cable (`!K`, `!H`, `!R`, `!L`) y scripts que abren todas las apps en el radio.

**Pruebas en el radio:** la versión se grabó y personalizó en un UV-32 con `wx.py`, y los scripts de prueba abrieron todas las apps y modos por el canal de prueba del cable. La página de instalación desde el navegador todavía no se usó en un radio.
