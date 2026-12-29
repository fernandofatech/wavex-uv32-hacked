---
title: Brazilian repeaters
description: Brazilian amateur repeaters on 2 m and 70 cm, from Anatel open data, by state and band, as CHIRP CSV for the channel editor.
nav: ferramentas
head: <script type="module" src="js/repetidoras.js"></script>
banner: duo
kicker: Open data
wide: true
---
# Brazilian repeaters

The licensed amateur repeaters in Brazil, on **2 m** and **70 cm**, taken from the public station list of Anatel (the Brazilian telecom regulator). Filter by state, band or city, download the CHIRP CSV or send it straight to the [channel editor](canais.html).

> [!AVISO]
> Anatel publishes each station frequency but **does not publish the tone (CTCSS)**, and the list only gives the two repeater frequencies, not which one is the output. Here the output is the one in the usual output range (146.6-147.4 MHz on 2 m; the higher one on 70 cm). **Check with the club or LABRE** before transmitting, and add the tone in the editor.

<div class="filtros"><label>State <select id="r-uf"><option value="">All</option></select></label><label>Band <select id="r-faixa"><option value="">2 m and 70 cm</option><option value="2m">2 m</option><option value="70cm">70 cm</option></select></label><input type="search" id="r-busca" placeholder="City or call sign" aria-label="City or call sign"></div>
<div class="ed-barra"><button type="button" class="botao principal" id="r-editor" disabled>Open in the channel editor</button><button type="button" class="botao" id="r-csv" disabled>Download filtered CSV</button></div>
<p class="msg" id="r-conta" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>State</th><th>City</th><th>Output (MHz)</th><th>Offset</th><th>Band</th><th>Call sign</th></tr></thead><tbody id="r-linhas"></tbody></table></div>

Everything at once: [repetidoras-br.csv](dados/repetidoras-br.csv) (CHIRP) and [repetidoras-br.json](dados/repetidoras-br.json).

## Where the data comes from {#fonte}

Source: **Anatel**, "Estações Licenciadas" (licensed stations) data set on the Brazilian open data portal (dados.gov.br), amateur service station file, extracted on <span id="r-data">see the file</span>. The portal lists the set as open data with attribution; the licence page could not be opened for an automatic check, so the source is credited here and in the CSV.

No personal data: the call sign only appears when the repeater belongs to a club or association (a legal entity). No names, addresses or coordinates.

The file is built by `site/tools/repetidoras.py` from the Anatel CSV; run it again to update.

### Why not other lists {#outras-listas}

Directories such as RepeaterBook have terms of use that do not allow copying the list, and the club and LABRE lists do not say whether they can be redistributed. OpenStreetMap has almost no Brazilian repeaters. So only what Anatel publishes as open data is used here.
