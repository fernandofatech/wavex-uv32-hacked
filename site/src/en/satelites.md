---
title: Satellites on the radio
description: Load the passes of the amateur satellites over your area into the UV-32, from the browser, no terminal. Your position stays in your browser.
nav: ferramentas
head: <script type="module" src="js/satelites-uv32.js"></script>
banner: uv32
kicker: Satellites in the browser
wide: true
---
# Satellites on the radio <span class="selo teste">tested on a computer</span>

This page does what `python3 tools/wx.py --port PORTA sat satelites.json` does, without a terminal: you say where you are, pick the satellites, it works out the passes for the coming days and writes them to the radio over the cable. Then just open the **Satellites** app (see the [satellites chapter](manual/satelites.html)). Back to [Home](index.html) · other firmwares at [firmware.moretes.com](https://firmware.moretes.com).

> [!NOTA]
> **Your position never leaves this browser.** The passes are worked out here, on your computer. Nothing goes to any server: the only thing the page downloads are the TLEs (the orbits), which are the same for everyone. The locator and your choices are kept only in this browser, for next time, and the **Forget** button erases them.

> [!TESTE]
> **Tested on a computer.** The file it makes is identical, byte for byte, to the one from `wx.py sat` (an automatic test checks it), and the writing uses the same code as the channel editor. Writing satellites from here has not been done on a radio yet. It only writes to the satellite area (0x1A8000): channels, firmware and languages are not touched.

<div id="sat-sem-serial" class="aviso nota" hidden><p>This browser cannot talk to the cable: you can work out the passes and download the file, but to write use Chrome or Edge on a computer.</p></div>

## 1. Where you are {#posicao}

Use **one** of these: the grid locator (4 or 6 characters, like FN31 or FN31pr), latitude and longitude in degrees (south and west negative), or the button that asks the browser for your location. Altitude is optional.

<div class="ed-barra"><label>Locator <input type="text" id="sat-loc" size="8" maxlength="6" autocomplete="off" spellcheck="false" placeholder="FN31pr"></label><label>Latitude <input type="text" id="sat-lat" size="10" inputmode="decimal" placeholder="41.7"></label><label>Longitude <input type="text" id="sat-lon" size="10" inputmode="decimal" placeholder="-72.7"></label><label>Altitude (m) <input type="text" id="sat-alt" size="6" inputmode="numeric" placeholder="0"></label></div>
<div class="ed-barra"><button type="button" class="botao" id="sat-gps">Use my location</button><button type="button" class="botao" id="sat-esquecer">Forget</button></div>
<p class="msg" id="sat-pos-msg" aria-live="polite"></p>
<p id="sat-pos-ok"></p>

## 2. Satellites {#satelites}

The same ones as in the `wx.py` example come ticked. The radio holds up to **16**. Downlink is where you listen; uplink and tone are for transmitting through the satellite (empty means receive only). The name goes to the radio screen, up to 7 characters. Check the frequencies before transmitting: satellites change modes and go off the air.

<div class="ed-resumo"><span id="sat-conta"></span></div>
<p class="msg" id="sat-msg-lista" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>Use</th><th>Name</th><th>Downlink (MHz)</th><th>Uplink (MHz)</th><th>Tone (Hz)</th><th>Receive mode</th><th>NORAD</th><th>Note</th></tr></thead><tbody id="sat-linhas"></tbody></table></div>

## 3. Orbits (TLEs) {#tles}

The page fetches the TLEs straight from [CelesTrak](https://celestrak.org/) (amateur group). If it does not answer, it uses this site's copy, refreshed every day. A TLE is good for a few days: the newer, the more accurate the pass.

<p class="msg" id="sat-tle" aria-live="polite"></p>
<div class="ed-barra"><button type="button" class="botao" id="sat-tle-de-novo">Fetch again</button></div>

## 4. Passes {#passagens}

The defaults are the ones from `wx.py`: 10 days and 5 degrees minimum elevation. The radio holds up to 890 passes.

<div class="ed-barra"><label>Days <input type="text" id="sat-dias" size="4" inputmode="numeric" value="10"></label><label>Minimum elevation (degrees) <input type="text" id="sat-minel" size="4" inputmode="numeric" value="5"></label><button type="button" class="botao principal" id="sat-calcular" disabled>Work out the passes</button></div>
<p class="msg" id="sat-msg-calc" aria-live="polite"></p>
<div class="ed-resumo" id="sat-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>When (local time)</th><th>Satellite</th><th>Max elevation</th><th>Length</th><th>Rises and sets</th><th>Downlink / uplink</th></tr></thead><tbody id="sat-passagens"><tr><td colspan="6" class="ed-vazio">Work out the passes to see the next ones.</td></tr></tbody></table></div>

## 5. Write to the radio {#gravar}

Radio on at the home screen, with the Hacked Edition and the programming cable. The page writes the satellite area, reads it back, compares and says **Satellites written and checked**. The radio restarts by itself at the end. The time comes from the radio's GPS: with no clock, set Settings › GPS to Always and wait for the fix.

<label class="marca-check"><input type="checkbox" id="sat-ciente"> <span>I understand that writing satellites from the browser has not been tested on a radio yet.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="sat-gravar" disabled>Write to the radio</button><button type="button" class="botao" id="sat-bin" disabled>Download the file (.bin)</button><button type="button" class="botao" id="sat-wx" disabled>Download for wx.py (.json and .tle)</button></div>
<p class="msg" id="sat-msg-gravar" aria-live="polite"></p>

## From a terminal {#terminal}

Still works. **Download for wx.py** saves `satelites.json` and `satelites.tle` with your choices; with both in the same folder:

```
python3 tools/wx.py --port PORTA sat satelites.json
python3 tools/wx.py --port PORTA sat satelites.json --days 7 --min-el 10
```

The `.bin` is the same image that goes to the radio (SAXB format, described in `docs/HARDWARE.md`), handy to check or keep.

## How it works {#como-funciona}

- Same maths as `wx.py`: SGP4 ([satellite.js](https://github.com/shashwatak/satellite-js), MIT license, copied into the site, no CDN), 20-second steps, 9 points per pass with direction, elevation and Doppler.
- It starts ten minutes before now, like `wx.py`. If you worked out the passes and took more than half an hour to write, the page works them out again first.
- The image holds up to 16 satellites and 890 passes and takes 32 KB at most. Writing erases only the 8 sectors of the satellite area, writes the header last (a write cut half-way leaves no broken list) and reads everything back.
- The test `site/tests/sat.test.mjs` checks that this page and `wx.py sat --dry` make the same bytes, with the same TLEs, position and time.
