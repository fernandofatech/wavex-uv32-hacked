---
title: Satélites en el radio
description: Cargue en el UV-32 los pases de los satélites de radioaficionado sobre su región, desde el navegador y sin terminal. Su posición queda solo en su navegador.
nav: ferramentas
head: <script type="module" src="js/satelites-uv32.js"></script>
banner: uv32
kicker: Satélites en el navegador
wide: true
---
# Satélites en el radio <span class="selo ok">probada en un radio</span>

Esta página hace lo que hace `python3 tools/wx.py --port PORTA sat satelites.json`, sin terminal: usted dice dónde está, elige los satélites, ella calcula los pases de los próximos días y los graba en el radio por el cable. Después solo abra el app **Satellites** (vea el [capítulo de satélites](manual/satelites.html)). Volver al [Inicio](index.html) · otros firmwares en [firmware.moretes.com](https://firmware.moretes.com).

> [!NOTA]
> **Su posición no sale de este navegador.** Los pases se calculan aquí, en su computadora. Nada va a ningún servidor: lo único que la página descarga de internet son los TLE (las órbitas), que son iguales para todos. El localizador y sus elecciones quedan guardados solo en este navegador, para la próxima vez, y el botón **Olvidar** los borra.

> [!TESTE]
> **Probada en un UV-32.** El archivo que genera es idéntico, byte a byte, al de `wx.py sat` (una prueba automática lo verifica). Grabado en un radio con la misma rutina de escritura de esta página, se leyó idéntico, y la app Satellites y el panel de la pantalla de inicio muestran los pasos. Solo escribe en el área de satélites (0x1A8000): canales, firmware e idiomas no se tocan.

<div id="sat-sem-serial" class="aviso nota" hidden><p>Este navegador no habla con el cable: puede calcular y descargar el archivo, pero para grabar use Chrome o Edge en una computadora.</p></div>

## 1. Dónde está usted {#posicao}

Use **una** de estas formas: el localizador (4 o 6 caracteres, como GF15 o GF15vc), la latitud y la longitud en grados (sur y oeste negativos), o el botón que pide la ubicación al navegador. La altitud es opcional.

<div class="ed-barra"><label>Localizador <input type="text" id="sat-loc" size="8" maxlength="6" autocomplete="off" spellcheck="false" placeholder="GF15vc"></label><label>Latitud <input type="text" id="sat-lat" size="10" inputmode="decimal" placeholder="-34.6"></label><label>Longitud <input type="text" id="sat-lon" size="10" inputmode="decimal" placeholder="-58.4"></label><label>Altitud (m) <input type="text" id="sat-alt" size="6" inputmode="numeric" placeholder="0"></label></div>
<div class="ed-barra"><button type="button" class="botao" id="sat-gps">Usar mi ubicación</button><button type="button" class="botao" id="sat-esquecer">Olvidar</button></div>
<p class="msg" id="sat-pos-msg" aria-live="polite"></p>
<p id="sat-pos-ok"></p>

## 2. Satélites {#satelites}

Vienen marcados los mismos del ejemplo del `wx.py`. El radio guarda hasta **16**. La bajada es donde usted escucha; la subida y el tono son para transmitir por el satélite (vacío quiere decir solo recepción). El nombre va a la pantalla del radio, con hasta 7 caracteres. Revise las frecuencias antes de transmitir: los satélites cambian de modo y salen del aire.

<div class="ed-resumo"><span id="sat-conta"></span></div>
<p class="msg" id="sat-msg-lista" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>Usar</th><th>Nombre</th><th>Bajada (MHz)</th><th>Subida (MHz)</th><th>Tono (Hz)</th><th>Modo de recepción</th><th>NORAD</th><th>Observación</th></tr></thead><tbody id="sat-linhas"></tbody></table></div>

## 3. Órbitas (TLE) {#tles}

La página busca los TLE directo en [CelesTrak](https://celestrak.org/) (grupo de radioaficionados). Si no responde, usa la copia de este sitio, que se actualiza todos los días. Un TLE vale pocos días: cuanto más nuevo, más preciso el pase.

<p class="msg" id="sat-tle" aria-live="polite"></p>
<div class="ed-barra"><button type="button" class="botao" id="sat-tle-de-novo">Buscar de nuevo</button></div>

## 4. Pases {#passagens}

Los valores por defecto son los del `wx.py`: 10 días y 5 grados de elevación mínima. El radio guarda hasta 890 pases.

<div class="ed-barra"><label>Días <input type="text" id="sat-dias" size="4" inputmode="numeric" value="10"></label><label>Elevación mínima (grados) <input type="text" id="sat-minel" size="4" inputmode="numeric" value="5"></label><button type="button" class="botao principal" id="sat-calcular" disabled>Calcular los pases</button></div>
<p class="msg" id="sat-msg-calc" aria-live="polite"></p>
<div class="ed-resumo" id="sat-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>Cuándo (hora local)</th><th>Satélite</th><th>Elevación máx.</th><th>Duración</th><th>Sale y se pone</th><th>Bajada / subida</th></tr></thead><tbody id="sat-passagens"><tr><td colspan="6" class="ed-vazio">Calcule para ver los próximos pases.</td></tr></tbody></table></div>

## 5. Grabar en el radio {#gravar}

Radio encendido en la pantalla de inicio, con la Hacked Edition y el cable de programación. La página graba el área de satélites, la lee de vuelta, compara y dice **Satélites grabados y verificados**. El radio se reinicia solo al final. La hora viene del GPS del radio: sin reloj, ponga Settings › GPS en Always y espere el fix.

<label class="marca-check"><input type="checkbox" id="sat-ciente"> <span>Entiendo que la grabación reemplaza los pasos que ya están en el radio.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="sat-gravar" disabled>Grabar en el radio</button><button type="button" class="botao" id="sat-bin" disabled>Descargar el archivo (.bin)</button><button type="button" class="botao" id="sat-wx" disabled>Descargar para el wx.py (.json y .tle)</button></div>
<p class="msg" id="sat-msg-gravar" aria-live="polite"></p>

## Desde la terminal {#terminal}

Sigue valiendo. **Descargar para el wx.py** guarda el `satelites.json` y el `satelites.tle` con sus elecciones; con los dos en la misma carpeta:

```
python3 tools/wx.py --port PORTA sat satelites.json
python3 tools/wx.py --port PORTA sat satelites.json --days 7 --min-el 10
```

El `.bin` es la misma imagen que va al radio (formato SAXB, descrito en `docs/HARDWARE.md`), útil para verificar o guardar.

## Cómo funciona {#como-funciona}

- La cuenta es la misma del `wx.py`: SGP4 ([satellite.js](https://github.com/shashwatak/satellite-js), licencia MIT, copiado al sitio, sin CDN), paso de 20 segundos, 9 puntos por pase con dirección, elevación y Doppler.
- Empieza diez minutos antes de ahora, como el `wx.py`. Si calculó y tardó más de media hora en grabar, la página rehace la cuenta antes.
- La imagen tiene hasta 16 satélites y 890 pases y ocupa como máximo 32 KB. La grabación borra solo los 8 sectores del área de satélites, escribe la cabecera al final (una grabación cortada a la mitad no deja una lista rota) y lee todo de vuelta.
- La prueba `site/tests/sat.test.mjs` verifica que esta página y el `wx.py sat --dry` generan los mismos bytes, con los mismos TLE, posición y hora.
