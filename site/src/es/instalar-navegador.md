---
title: Instalar desde el navegador (beta)
description: Asistente paso a paso para hacer el respaldo, grabar la Hacked Edition y personalizar el UV-32 desde Chrome o Edge, con el cable. Nada sale de su computadora.
nav: instalar
head: <script type="module" src="js/instalar-uv32.js"></script>
banner: uv32
kicker: Asistente en el navegador
---
# Instalar desde el navegador <span class="selo beta">beta</span>

Un asistente de cinco pasos, todo en su navegador: los archivos descargados y el respaldo quedan en su computadora, nada se envía a ningún lado. Necesita **Chrome o Edge en una computadora** (Web Serial) y el cable de programación de dos pines (CH340).

> [!PERIGO]
> **En el UV-32 no hay vuelta al firmware de fábrica de Baofeng.** El radio no entrega una copia del firmware original y no existe un archivo de fábrica para volver a grabar. Después de grabar, el radio queda en WaveX (se puede grabar cualquier versión de WaveX de nuevo). Si es posible que quiera volver al original, **no grabe**.

> [!AVISO]
> Solo para el **Baofeng UV-32**. Esta página es **beta**: el protocolo se verificó byte a byte contra la herramienta `tools/wx.py`, pero esta página todavía no se usó en un radio de verdad. La lista de lo que falta probar está al final. El radio solo transmite en 144-148 y 430-440 MHz, y transmitir requiere licencia de radioaficionado. ¿Fuera de Brasil? El bloqueo es el mismo en todas partes: usted es responsable de cumplir las reglas de su país y los privilegios de su licencia.

<p id="sem-serial" class="msg ruim" hidden>Este navegador no tiene Web Serial. Use Chrome o Edge en una computadora (no funciona en el celular ni en Firefox o Safari).</p>

<div id="suporte" class="suporte" hidden></div>

<ul class="precisa" aria-label="Va a necesitar">
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="8" width="14" height="14" rx="2"/><path d="M9 8V2M9 13h6M9 17h6"/></svg><span>Un <strong>UV-32</strong> (solo ese modelo)</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v14M8 6l4-4 4 4M7 12v2a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-2"/><circle cx="12" cy="19" r="2.5"/></svg><span><strong>Cable de dos pines</strong> con CH340</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span><strong>Chrome o Edge</strong> en una computadora</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg><span>Unos minutos, con CHIRP cerrado</span></li>
</ul>

<ol class="passos">
<li class="passo" id="passo-backup" data-estado="aberto">
<h2>Respaldo del radio</h2>
<p>Si el radio <strong>ya tiene WaveX 8.5 o más reciente</strong> (cualquier edición), el respaldo copia el chip de memoria completo (2 MB: canales, zonas, repetidoras, Studio, imagen de inicio). Tarda algunos minutos.</p>
<ol>
<li>Cierre CHIRP y otros programas que usen el puerto.</li>
<li>Encienda el radio normalmente y déjelo en la pantalla de inicio. Conecte el cable bien hasta el fondo.</li>
<li>Haga clic en <strong>Hacer respaldo</strong> y elija el puerto <strong>USB-SERIAL CH340</strong>.</li>
</ol>
<p><button class="botao principal" id="b-backup" type="button">Hacer respaldo</button> <button class="botao" id="b-backup-parar" type="button" hidden>Detener</button></p>
<progress id="p-backup" max="1" value="0" hidden></progress>
<p id="m-backup" class="msg" aria-live="polite"></p>
<p>Después de descargarlo, <strong>verifique el archivo</strong>: elija aquí el respaldo que guardó.</p>
<p><input type="file" id="f-confere" accept=".bin"></p>
<p id="m-confere" class="msg" aria-live="polite"></p>
<details>
<summary>Mi radio todavía tiene el firmware de fábrica</summary>
<p>El firmware de fábrica no responde al respaldo: no hay nada que copiar. Los canales del firmware de fábrica no pasan a WaveX; anótelos o expórtelos con CHIRP antes, si quiere.</p>
<label class="marca-check"><input type="checkbox" id="c-fabrica"> <span>Mi radio tiene el firmware de fábrica y entiendo que <strong>no vuelve</strong> a ese firmware después de grabar.</span></label>
</details>
</li>

<li class="passo" id="passo-instalar" data-estado="bloqueado">
<h2>Grabar la Hacked Edition</h2>
<fieldset id="fs-instalar" disabled>
<p><label for="s-versao">Versión</label><br><select id="s-versao"><option>cargando...</option></select></p>
<label class="marca-check"><input type="checkbox" id="c-escuta"> <span>Solo recepción: el radio nunca transmite (bueno para quien todavía no tiene licencia).</span></label>
<label class="marca-check"><input type="checkbox" id="c-modelo"> <span>Mi radio es un <strong>Baofeng UV-32</strong>.</span></label>
<label class="marca-check"><input type="checkbox" id="c-volta"> <span>Entiendo que <strong>no hay vuelta</strong> al firmware de fábrica y grabo bajo mi propio riesgo.</span></label>
<ol>
<li>Cable conectado, radio encendido.</li>
<li>Haga clic en <strong>Grabar</strong> y elija el puerto. La página pone el radio en modo de actualización por sí sola: no hace falta mantener ninguna tecla presionada.</li>
<li>Si se lo pide, apague el radio, espere dos segundos y enciéndalo de nuevo. Tarda unos 15 segundos.</li>
<li>Cuando el radio muestre una frecuencia, quite el cable para escuchar el altavoz.</li>
</ol>
<p><button class="botao principal" id="b-gravar" type="button">Grabar</button> <button class="botao" id="b-gravar-parar" type="button" hidden>Cancelar</button></p>
<progress id="p-gravar" max="1" value="0" hidden></progress>
<p id="m-gravar" class="msg" aria-live="polite"></p>
</fieldset>
<details><summary>Registro</summary><pre id="log" class="log"></pre></details>
</li>

<li class="passo" id="passo-idioma" data-estado="aberto">
<h2 id="idioma">Idioma de las pantallas</h2>
<p>Desde la hx2, las palabras en portugués y español van en un paquete aparte (<code>idiomas-hx.lng</code>, 13 KB) en la memoria del radio, en 0x1F9000. <strong>Sin él el radio muestra inglés.</strong> Radio encendido en la pantalla de inicio, cable conectado. Después elígelo en <kbd>OK</kbd> › Settings, página 9 (tecla <kbd>9</kbd>), fila Idioma.</p>
<label class="marca-check"><input type="checkbox" id="c-idioma" checked> <span>Enviar el idioma justo después de grabar (recomendado).</span></label>
<p><button class="botao principal" id="b-idioma" type="button">Enviar el idioma al radio</button> <a id="a-idioma" class="pequeno" href="instalar.html#downloads" download hidden>Descargar el paquete de idiomas</a></p>
<progress id="p-idioma" max="1" value="0" hidden></progress>
<p id="m-idioma" class="msg" aria-live="polite"></p>
<p class="pequeno">Desde la terminal: <code>python3 tools/wx.py --port PORTA lang idiomas-hx.lng</code></p>
</li>

<li class="passo" id="passo-personalizar" data-estado="aberto">
<h2>Personalizar: su indicativo y la imagen de inicio</h2>
<p>El firmware viene sin el indicativo de nadie. Lo que escriba aquí va solo a <strong>su</strong> radio, por el cable, y aparece en la imagen de inicio y en el panel de la pantalla de inicio. Radio encendido en la pantalla de inicio, cable conectado.</p>
<p><label for="t-call">Indicativo (hasta 11 letras)</label><br><input type="text" id="t-call" maxlength="11" autocomplete="off" spellcheck="false" placeholder="PY2ABC"></p>
<p><label for="t-linha2">Segunda línea (hasta 23 letras)</label><br><input type="text" id="t-linha2" maxlength="23" autocomplete="off" spellcheck="false"></p>
<p><label for="f-imagem">Imagen de inicio (opcional; si no elige ninguna, va la de la versión)</label><br><input type="file" id="f-imagem" accept="image/*"></p>
<canvas id="cv-imagem" width="240" height="320" class="tela" aria-label="Vista previa de la imagen de inicio"></canvas>
<label class="marca-check"><input type="checkbox" id="c-imagem" checked> <span>Enviar también la imagen de inicio (2 a 3 minutos).</span></label>
<p><button class="botao principal" id="b-personalizar" type="button">Enviar al radio</button></p>
<progress id="p-personalizar" max="1" value="0" hidden></progress>
<p id="m-personalizar" class="msg" aria-live="polite"></p>
<h3 id="voz">Voz en portugués (opcional)</h3>
<p>El radio anuncia el canal, la frecuencia y los avisos en portugués con el paquete de voz de la versión (<code>voz-ptbr.bin</code>, GPL-3.0, unos minutos por el cable). Radio encendido en la pantalla de inicio, cable conectado. La voz viene desactivada: después de enviarla, actívela en <kbd>OK</kbd> › Settings › Speak.</p>
<p><button class="botao" id="b-voz" type="button">Enviar la voz al radio</button> <a id="a-voz" class="pequeno" href="instalar.html#downloads" download hidden>Descargar el paquete de voz</a></p>
<progress id="p-voz" max="1" value="0" hidden></progress>
<p id="m-voz" class="msg" aria-live="polite"></p>
<p class="pequeno">Desde la terminal: <code>python3 tools/wx.py --port PORTA voice voz-ptbr.bin</code></p>
</li>

<li class="passo" id="passo-voltar" data-estado="aberto">
<h2>Volver atrás</h2>
<p><strong>Al firmware de fábrica: no se puede.</strong> Lo que sí se puede hacer:</p>
<ul>
<li>Grabar de nuevo la Hacked Edition, otra versión de ella, o el <a href="ferramenta/index.html">WaveX original</a> (grabador del proyecto WaveX, en inglés). El cargador del radio nunca se borra, así que una grabación interrumpida se puede repetir.</li>
<li>Guardar el respaldo del paso 1. Es la copia completa del chip de memoria y sirve para recuperar canales y ajustes con las herramientas de WaveX.</li>
</ul>
</li>
</ol>

## Lo que todavía falta probar en un radio

Esta página se verificó en la computadora contra `tools/wx.py`, que ya grabó y personalizó un UV-32. Falta confirmar, en un radio, desde la página:

- el respaldo completo de 2 MB por el enlace de WaveX 8.5+ y la velocidad;
- la grabación por el cargador con el eco del cable K-plug, en Windows, Mac y Linux;
- la grabación partiendo del firmware de fábrica (primera instalación) y partiendo de otro WaveX;
- el Studio con indicativo y segunda línea, y la imagen de inicio elegida por el usuario;
- el tema Studio (`T 5`) después de enviar el Studio;
- la opción solo recepción.

¿Encontró algo? Abra un [reporte en GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues) con el sistema, el navegador y el registro de esta página.
