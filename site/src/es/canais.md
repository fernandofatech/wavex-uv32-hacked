---
title: Editor de canales
description: Abre la copia del asistente del UV-32, edita los canales en una tabla, importa y exporta CSV de CHIRP y graba de vuelta por el cable.
nav: ferramentas
head: <script type="module" src="js/editor-canais-uv32.js"></script>
banner: duo
kicker: Canales en el navegador
wide: true
---
# Editor de canales <span class="selo beta">beta</span>

Abre la copia que guardó el [asistente desde el navegador](instalar-navegador.html) (el archivo `.bin` de 2 MB), lee la lista del radio por el cable o empieza desde un CSV de CHIRP. Edita la tabla y graba de vuelta: la lista entera va al área de canales (0x1F0000) como la graba `tools/wx.py channels`, y se lee de vuelta y se comprueba.

> [!AVISO]
> **Beta.** La grabación usa el mismo código del asistente, que aún no se probó en un radio. Antes de grabar, ten una copia reciente. Leer, editar y exportar no tocan el radio.

> [!NOTA]
> Transmisión solo en **144-148** y **430-440 MHz**. Un canal que transmitiría fuera de eso pasa a **solo recepción**, con un aviso en la fila. El firmware aplica el mismo bloqueo en el radio. El editor verifica con la tabla de Brasil; en el radio vale la región elegida en Settings › Región.

<div id="ed-sem-serial" class="aviso nota" hidden><p>Este navegador no habla con el cable: puedes abrir, editar y exportar, pero para leer o grabar usa Chrome o Edge en un ordenador.</p></div>

<div class="ed-barra"><label class="botao principal">Abrir copia o CSV<input type="file" id="ed-abrir" accept=".bin,.csv,text/csv"></label><button type="button" class="botao" id="ed-ler">Leer el radio</button><button type="button" class="botao" id="ed-novo">Canal nuevo</button><button type="button" class="botao" id="ed-csv" disabled>Exportar CSV de CHIRP</button></div>
<p class="msg" id="ed-msg" aria-live="polite"></p>
<div class="ed-resumo" id="ed-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>#</th><th>Nombre</th><th>RX (MHz)</th><th>Desplaz.</th><th>Desplaz. o TX</th><th>Tono</th><th>Modo</th><th>Potencia</th><th>Barre</th><th>Zona</th><th>Aviso</th><th></th></tr></thead><tbody id="ed-linhas"></tbody></table></div>
<label class="marca-check"><input type="checkbox" id="ed-ok"> <span>Tengo una copia reciente de este radio y entiendo que la grabación desde el navegador aún no se probó en un radio.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="ed-gravar" disabled>Grabar en el radio</button></div>

## Cómo funciona {#como-funciona}

- La copia `.bin` del asistente es la memoria entera del radio (2 MB); el editor lee solo la lista de canales (0x1F0000) y los nombres de las zonas (0x1F8000).
- Grabar sustituye la lista entera, hasta 1000 canales, como `wx.py channels`. Antes, el editor comprueba que el área tiene una lista de canales o está vacía; si tiene otra cosa, no graba.
- La lista se lee de vuelta y se compara byte a byte. Reinicia el radio para que lea la lista nueva.
- El tono, el desplazamiento y la zona se guardan a la manera de WaveX; el editor no toca un canal que no cambiaste.

## Formatos {#formatos}

| Archivo | Abre | Guarda |
| --- | --- | --- |
| Copia del asistente (`.bin`, 2 MB) | sí | no: la copia sigue siendo la original |
| CSV de CHIRP (el mismo de `wx.py channels`) | sí (añade) | sí |
| Lista de [repetidoras](repetidoras.html) | sí (desde el botón de esa página) | |
