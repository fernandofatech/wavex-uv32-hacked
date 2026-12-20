---
title: Channel editor
description: Open the UV-32 installer backup, edit the channels in a table, import and export CHIRP CSV and write back over the cable.
nav: ferramentas
head: <script type="module" src="js/editor-canais-uv32.js"></script>
banner: duo
kicker: Channels in the browser
wide: true
---
# Channel editor <span class="selo beta">beta</span>

Open the backup the [browser installer](instalar-navegador.html) saved (the 2 MB `.bin` file), or read the list from the radio over the cable, or start from a CHIRP CSV. Edit the table and write back: the whole list goes to the channel area (0x1F0000) the way `tools/wx.py channels` writes it, and it is read back and checked.

> [!AVISO]
> **Beta.** Writing uses the same code as the installer, which has not been tested on a radio yet. Have a recent backup before writing. Reading, editing and exporting do not touch the radio.

> [!NOTA]
> Transmit only on **144-148** and **430-440 MHz**. A channel that would transmit outside them becomes **receive only**, with a note on the row. The firmware enforces the same lock on the radio. The editor checks against the Brazilian table; on the radio the region chosen in Settings › Region applies.

<div id="ed-sem-serial" class="aviso nota" hidden><p>This browser cannot talk to the cable: you can open, edit and export, but to read or write use Chrome or Edge on a computer.</p></div>

<div class="ed-barra"><label class="botao principal">Open backup or CSV<input type="file" id="ed-abrir" accept=".bin,.csv,text/csv"></label><button type="button" class="botao" id="ed-ler">Read the radio</button><button type="button" class="botao" id="ed-novo">New channel</button><button type="button" class="botao" id="ed-csv" disabled>Export CHIRP CSV</button></div>
<p class="msg" id="ed-msg" aria-live="polite"></p>
<div class="ed-resumo" id="ed-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>#</th><th>Name</th><th>RX (MHz)</th><th>Duplex</th><th>Offset or TX</th><th>Tone</th><th>Mode</th><th>Power</th><th>Scan</th><th>Zone</th><th>Note</th><th></th></tr></thead><tbody id="ed-linhas"></tbody></table></div>
<label class="marca-check"><input type="checkbox" id="ed-ok"> <span>I have a recent backup of this radio and I understand that writing from the browser has not been tested on a radio yet.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="ed-gravar" disabled>Write to the radio</button></div>

## How it works {#como-funciona}

- The installer `.bin` backup is the whole radio memory (2 MB); the editor reads only the channel list (0x1F0000) and the zone names (0x1F8000).
- Writing replaces the whole list, up to 1000 channels, as `wx.py channels` does. First the editor checks that the area holds a channel list or is empty; if it holds something else, nothing is written.
- The list is read back and compared byte by byte. Restart the radio so it reads the new list.
- Tone, offset and zone are stored the WaveX way; the editor does not touch a channel you did not change.

## Formats {#formatos}

| File | Opens | Saves |
| --- | --- | --- |
| Installer backup (`.bin`, 2 MB) | yes | no: the backup stays the original |
| CHIRP CSV (the same as `wx.py channels`) | yes (adds) | yes |
| [Repeater](repetidoras.html) list | yes (from that page's button) | |
