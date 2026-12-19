---
title: ¿Cuál es mi radio?
description: Cómo saber si tu radio es un Baofeng UV-32, si tiene el firmware de fábrica, WaveX o la Hacked Edition, y qué camino le sirve.
nav: ferramentas
head: <script type="module" src="js/meu-radio.js"></script>
banner: duo
kicker: Antes de grabar
---
# ¿Cuál es mi radio?

La Hacked Edition es para el **Baofeng UV-32** (pantalla a color grande, GPS y Bluetooth). Antes de grabar, mira qué firmware tiene: **en el UV-32 no hay vuelta al firmware de fábrica**.

## Paso a paso {#passo-a-passo}

1. Mira el modelo en la etiqueta debajo de la batería: tiene que decir **UV-32**.
2. Enciende el radio y mira la pantalla de inicio. WaveX muestra la palabra **WaveX**; el firmware de fábrica no.
3. En WaveX la versión aparece abajo en la pantalla de inicio y en la última línea de <kbd>OK</kbd> › Settings, como **WaveX 9.0 HX1** o **WaveX 9.0 HX2** (la Hacked Edition) o solo **WaveX 9.0** (el WaveX original).
4. Con el cable, el [asistente](instalar-navegador.html) también dice la versión: WaveX 8.5 o más nuevo responde con su número; antes aparece "8.4 o anterior".

<figure class="figura"><svg viewBox="0 0 520 300" role="img" aria-label="Ilustración: pantalla de inicio de WaveX con la versión abajo."><rect x="140" y="14" width="240" height="280" rx="24" fill="#1c2430" stroke="#3a4656" stroke-width="3"/><rect x="170" y="40" width="180" height="200" rx="8" fill="#0b1118" stroke="#4b5a6c"/><text x="260" y="120" text-anchor="middle" font-family="sans-serif" font-size="28" font-weight="700" fill="#2eb7ff">WaveX</text><text x="260" y="150" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#9fb0c2">pantalla de inicio</text><text x="260" y="226" text-anchor="middle" font-family="monospace" font-size="12" fill="#6f8296">WaveX 9.0 HX2</text><path d="M400 222h-46" stroke="#9fb0c2" stroke-dasharray="4 4"/><text x="406" y="226" font-family="sans-serif" font-size="13" fill="#9fb0c2">la versión</text></svg><figcaption>Ilustración, no es foto.</figcaption></figure>

## Qué quiere decir cada resultado {#resultados}

| El radio tiene | Qué hacer |
| --- | --- |
| Firmware de fábrica de Baofeng | se puede grabar con el [asistente](instalar-navegador.html) o `wx.py`, pero **no hay vuelta**: el original no se puede volver a grabar |
| WaveX (cualquier versión) | graba la Hacked Edition encima; canales y Studio se mantienen |
| WaveX 9.0 HX1 o HX2 | ya es la Hacked Edition; para los idiomas de la hx2, envía el paquete con el [asistente](instalar-navegador.html#idioma) |
| Otro radio (UV-5R, UV-5R Mini, UV-K5...) | no sirve: el archivo es solo para el UV-32 |

> [!PERIGO]
> No hay vuelta al firmware de fábrica en el UV-32. Si puedes querer el original de vuelta, no grabes.

## Ayuda para decidir {#decidir}

<form class="decide" id="decide"><fieldset><legend>¿La etiqueta dice UV-32?</legend><label><input type="radio" name="tipo" value="sim"> Sí</label><label><input type="radio" name="tipo" value="nao"> No</label><label><input type="radio" name="tipo" value="nsei"> No sé</label></fieldset><fieldset><legend>¿Qué muestra la pantalla de inicio?</legend><label><input type="radio" name="fw" value="fab"> Nada de WaveX (fábrica)</label><label><input type="radio" name="fw" value="wavex"> WaveX</label><label><input type="radio" name="fw" value="hx"> WaveX 9.0 HX1 / HX2</label></fieldset><output id="decide-r" aria-live="polite"></output><div hidden id="decide-respostas"><div data-r="sim|fab" hidden>Se puede grabar, pero <strong>no hay vuelta</strong> al firmware de fábrica. Lee entera la <a href="instalar.html">instalación</a> antes.</div><div data-r="sim|wavex" hidden>Graba la Hacked Edition encima con el <a href="instalar-navegador.html">asistente</a>. Canales y Studio se mantienen.</div><div data-r="sim|hx" hidden>Ya tienes la Hacked Edition. Para cambiar canales, usa el <a href="canais.html">editor de canales</a>.</div><div data-r="*" hidden>Detente aquí: mira el modelo en la etiqueta. El archivo es solo para el UV-32.</div></div></form>
