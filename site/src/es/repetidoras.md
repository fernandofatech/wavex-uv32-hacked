---
title: Repetidoras de Brasil
description: Repetidoras de radioaficionado de Brasil en 2 m y 70 cm, de los datos abiertos de Anatel, por estado y banda, en CSV de CHIRP para el editor de canales.
nav: ferramentas
head: <script type="module" src="js/repetidoras.js"></script>
banner: duo
kicker: Datos abiertos
wide: true
---
# Repetidoras de Brasil

Las repetidoras de radioaficionado con licencia en Brasil, en **2 m** y **70 cm**, sacadas de la lista pública de estaciones de Anatel (el regulador brasileño). Filtra por estado, banda o ciudad, descarga el CSV de CHIRP o envíalo directo al [editor de canales](canais.html).

> [!AVISO]
> Anatel publica la frecuencia de cada estación pero **no publica el tono (CTCSS)**, y la lista da solo las dos frecuencias de la repetidora, no cuál es la de salida. Aquí la de salida es la que está en el rango usual de salida (146,6-147,4 MHz en 2 m; la más alta en 70 cm). **Confírmalo con el club o la LABRE** antes de transmitir, y añade el tono en el editor.

<div class="filtros"><label>Estado <select id="r-uf"><option value="">Todos</option></select></label><label>Banda <select id="r-faixa"><option value="">2 m y 70 cm</option><option value="2m">2 m</option><option value="70cm">70 cm</option></select></label><input type="search" id="r-busca" placeholder="Ciudad o indicativo" aria-label="Ciudad o indicativo"></div>
<div class="ed-barra"><button type="button" class="botao principal" id="r-editor" disabled>Abrir en el editor de canales</button><button type="button" class="botao" id="r-csv" disabled>Descargar CSV del filtro</button></div>
<p class="msg" id="r-conta" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>Estado</th><th>Ciudad</th><th>Salida (MHz)</th><th>Desplaz.</th><th>Banda</th><th>Indicativo</th></tr></thead><tbody id="r-linhas"></tbody></table></div>

Todo de una vez: [repetidoras-br.csv](dados/repetidoras-br.csv) (CHIRP) y [repetidoras-br.json](dados/repetidoras-br.json).

## De dónde vienen los datos {#fonte}

Fuente: **Anatel**, conjunto "Estações Licenciadas" (estaciones con licencia) del portal de datos abiertos de Brasil (dados.gov.br), archivo de estaciones del servicio de radioaficionado, extraído el <span id="r-data">ver el archivo</span>. El portal lista el conjunto como dato abierto con atribución; la página de la licencia no se pudo abrir para una comprobación automática, por eso la fuente se cita aquí y en el CSV.

Sin datos personales: el indicativo solo aparece cuando la repetidora es de un club o asociación (persona jurídica). Sin nombres, direcciones ni coordenadas.

El archivo lo genera `site/tools/repetidoras.py` a partir del CSV de Anatel; ejecútalo de nuevo para actualizar.

### Por qué no otras listas {#outras-listas}

Directorios como RepeaterBook tienen términos de uso que no permiten copiar la lista, y las listas de clubes y de la LABRE no dicen si se pueden redistribuir. OpenStreetMap casi no tiene repetidoras de Brasil. Por eso aquí solo entra lo que Anatel publica como dato abierto.
