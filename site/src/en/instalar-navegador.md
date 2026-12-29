---
title: Install from the browser (beta)
description: Step-by-step assistant to back up, flash the Hacked Edition and customize the UV-32 from Chrome or Edge, with the cable. Nothing leaves your computer.
nav: instalar
head: <script type="module" src="js/instalar-uv32.js"></script>
banner: uv32
kicker: Browser assistant
---
# Install from the browser <span class="selo beta">beta</span>

A five-step assistant, all in your browser: the downloaded files and the backup stay on your computer, nothing is sent anywhere. You need **Chrome or Edge on a computer** (Web Serial) and the two-pin programming cable (CH340).

> [!PERIGO]
> **On the UV-32 there is no way back to the Baofeng factory firmware.** The radio does not hand over a copy of the original firmware and there is no factory file to flash back. Once flashed, the radio stays on WaveX (you can flash any WaveX version again). If you might want the original back, **do not flash**.

> [!AVISO]
> For the **Baofeng UV-32** only. This page is **beta**: the protocol was checked byte by byte against the `tools/wx.py` tool, but this page has not yet been used on a real radio. The list of what is still to be tested is at the end. The radio only transmits on 144-148 and 430-440 MHz, and transmitting requires an amateur radio license. Outside Brazil? The lock is the same everywhere: you are responsible for following your own country's rules and your license privileges.

<p id="sem-serial" class="msg ruim" hidden>This browser does not have Web Serial. Use Chrome or Edge on a computer (it does not work on a phone, nor in Firefox or Safari).</p>

<div id="suporte" class="suporte" hidden></div>

<ul class="precisa" aria-label="You will need">
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="8" width="14" height="14" rx="2"/><path d="M9 8V2M9 13h6M9 17h6"/></svg><span>A <strong>UV-32</strong> (this model only)</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v14M8 6l4-4 4 4M7 12v2a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-2"/><circle cx="12" cy="19" r="2.5"/></svg><span><strong>Two-pin cable</strong> with CH340</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span><strong>Chrome or Edge</strong> on a computer</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg><span>A few minutes, CHIRP closed</span></li>
</ul>

<ol class="passos">
<li class="passo" id="passo-backup" data-estado="aberto">
<h2>Radio backup</h2>
<p>If the radio <strong>already runs WaveX 8.5 or newer</strong> (any edition), the backup copies the whole memory chip (2 MB: channels, zones, repeaters, Studio, startup image). It takes a few minutes.</p>
<ol>
<li>Close CHIRP and other programs that use the port.</li>
<li>Turn the radio on normally and leave it on the home screen. Push the cable all the way in.</li>
<li>Click <strong>Make backup</strong> and choose the <strong>USB-SERIAL CH340</strong> port.</li>
</ol>
<p><button class="botao principal" id="b-backup" type="button">Make backup</button> <button class="botao" id="b-backup-parar" type="button" hidden>Stop</button></p>
<progress id="p-backup" max="1" value="0" hidden></progress>
<p id="m-backup" class="msg" aria-live="polite"></p>
<p>After downloading, <strong>check the file</strong>: choose here the backup you saved.</p>
<p><input type="file" id="f-confere" accept=".bin"></p>
<p id="m-confere" class="msg" aria-live="polite"></p>
<details>
<summary>My radio still has the factory firmware</summary>
<p>The factory firmware does not answer the backup: there is nothing to copy. Factory firmware channels do not carry over to WaveX; write them down or export them with CHIRP first, if you want.</p>
<label class="marca-check"><input type="checkbox" id="c-fabrica"> <span>My radio has the factory firmware and I understand it <strong>cannot go back</strong> to that firmware after flashing.</span></label>
</details>
</li>

<li class="passo" id="passo-instalar" data-estado="bloqueado">
<h2>Flash the Hacked Edition</h2>
<fieldset id="fs-instalar" disabled>
<p><label for="s-versao">Version</label><br><select id="s-versao"><option>loading...</option></select></p>
<label class="marca-check"><input type="checkbox" id="c-escuta"> <span>Receive only: the radio never transmits (good if you do not have a license yet).</span></label>
<label class="marca-check"><input type="checkbox" id="c-modelo"> <span>My radio is a <strong>Baofeng UV-32</strong>.</span></label>
<label class="marca-check"><input type="checkbox" id="c-volta"> <span>I understand there is <strong>no way back</strong> to the factory firmware and I flash at my own risk.</span></label>
<ol>
<li>Cable plugged in, radio on.</li>
<li>Click <strong>Flash</strong> and choose the port. The page puts the radio into update mode by itself: no key to hold.</li>
<li>If it asks, turn the radio off, wait two seconds and turn it on again. It takes about 15 seconds.</li>
<li>When the radio shows a frequency, unplug the cable to hear the speaker.</li>
</ol>
<p><button class="botao principal" id="b-gravar" type="button">Flash</button> <button class="botao" id="b-gravar-parar" type="button" hidden>Cancel</button></p>
<progress id="p-gravar" max="1" value="0" hidden></progress>
<p id="m-gravar" class="msg" aria-live="polite"></p>
</fieldset>
<details><summary>Log</summary><pre id="log" class="log"></pre></details>
</li>

<li class="passo" id="passo-idioma" data-estado="aberto">
<h2 id="idioma">Screen language</h2>
<p>From hx2 on, the Portuguese and Spanish words live in a separate pack (<code>idiomas-hx.lng</code>, 13 KB) in the radio memory, at 0x1F9000. <strong>Without it the radio shows English.</strong> Radio on, on the home screen, cable plugged in. Then pick it in <kbd>OK</kbd> › Settings, page 9 (key <kbd>9</kbd>), Language row.</p>
<label class="marca-check"><input type="checkbox" id="c-idioma" checked> <span>Send the language right after flashing (recommended).</span></label>
<p><button class="botao principal" id="b-idioma" type="button">Send the language to the radio</button> <a id="a-idioma" class="pequeno" href="instalar.html#downloads" download hidden>Download the language pack</a></p>
<progress id="p-idioma" max="1" value="0" hidden></progress>
<p id="m-idioma" class="msg" aria-live="polite"></p>
<p class="pequeno">From the terminal: <code>python3 tools/wx.py --port PORTA lang idiomas-hx.lng</code></p>
</li>

<li class="passo" id="passo-personalizar" data-estado="aberto">
<h2>Customize: your callsign and the startup screen</h2>
<p>The firmware comes without anybody's callsign. What you type here goes only to <strong>your</strong> radio, over the cable, and shows up on the startup screen and on the home screen panel. Radio on at the home screen, cable plugged in.</p>
<p><label for="t-call">Callsign (up to 11 characters)</label><br><input type="text" id="t-call" maxlength="11" autocomplete="off" spellcheck="false" placeholder="PY2ABC"></p>
<p><label for="t-linha2">Second line (up to 23 characters)</label><br><input type="text" id="t-linha2" maxlength="23" autocomplete="off" spellcheck="false"></p>
<p><label for="f-imagem">Startup image (optional; if you choose none, the release image is used)</label><br><input type="file" id="f-imagem" accept="image/*"></p>
<canvas id="cv-imagem" width="240" height="320" class="tela" aria-label="Startup image preview"></canvas>
<label class="marca-check"><input type="checkbox" id="c-imagem" checked> <span>Also send the startup image (2 to 3 minutes).</span></label>
<p><button class="botao principal" id="b-personalizar" type="button">Send to the radio</button></p>
<progress id="p-personalizar" max="1" value="0" hidden></progress>
<p id="m-personalizar" class="msg" aria-live="polite"></p>
<h3 id="voz">Portuguese voice (optional)</h3>
<p>The radio announces the channel, the frequency and warnings in Portuguese with the release voice pack (<code>voz-ptbr.bin</code>, GPL-3.0, a few minutes over the cable). Radio on at the home screen, cable plugged in. The voice comes turned off: after sending, turn it on in <kbd>OK</kbd> › Settings › Speak.</p>
<p><button class="botao" id="b-voz" type="button">Send the voice to the radio</button> <a id="a-voz" class="pequeno" href="instalar.html#downloads" download hidden>Download the voice pack</a></p>
<progress id="p-voz" max="1" value="0" hidden></progress>
<p id="m-voz" class="msg" aria-live="polite"></p>
<p class="pequeno">From the terminal: <code>python3 tools/wx.py --port PORTA voice voz-ptbr.bin</code></p>
</li>

<li class="passo" id="passo-voltar" data-estado="aberto">
<h2>Going back</h2>
<p><strong>To the factory firmware: not possible.</strong> What you can do:</p>
<ul>
<li>Flash the Hacked Edition again, another version of it, or the <a href="ferramenta/index.html">original WaveX</a> (the WaveX project flasher, in English). The radio's bootloader is never erased, so an interrupted flash can be repeated.</li>
<li>Keep the backup from step 1. It is the complete copy of the memory chip and can be used to recover channels and settings with the WaveX tools.</li>
</ul>
</li>
</ol>

## What still needs to be tested on a radio

This page was checked on the computer against `tools/wx.py`, which has already flashed and customized a UV-32. Still to be confirmed on a radio, through this page:

- the full 2 MB backup over the WaveX 8.5+ link, and its speed;
- flashing through the bootloader with the K-plug cable echo, on Windows, Mac and Linux;
- flashing starting from the factory firmware (first install) and starting from another WaveX;
- Studio with callsign and second line, and a startup image chosen by the user;
- the Studio theme (`T 5`) after sending Studio;
- the receive-only option.

Found something? Open a [GitHub issue](https://github.com/fernandofatech/wavex-uv32-hacked/issues) with your operating system, browser and the log from this page.
