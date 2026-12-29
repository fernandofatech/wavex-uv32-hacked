---
title: Which radio do I have?
description: How to tell whether your radio is a Baofeng UV-32, whether it runs the stock firmware, WaveX or the Hacked Edition, and which path fits it.
nav: ferramentas
head: <script type="module" src="js/meu-radio.js"></script>
banner: duo
kicker: Before flashing
---
# Which radio do I have?

The Hacked Edition is for the **Baofeng UV-32** (big colour screen, GPS and Bluetooth). Before flashing, see which firmware it runs: **on the UV-32 there is no way back to the stock firmware**.

## Step by step {#passo-a-passo}

1. Check the model on the label under the battery: it must say **UV-32**.
2. Switch the radio on and look at the start-up screen. WaveX shows the word **WaveX**; the stock firmware does not.
3. On WaveX the version is shown at the bottom of the start-up screen and on the last line of <kbd>OK</kbd> › Settings, as **WaveX 9.0 HX1** or **WaveX 9.0 HX2** (the Hacked Edition) or just **WaveX 9.0** (the original WaveX).
4. Over the cable the [installer](instalar-navegador.html) also tells the version: WaveX 8.5 or newer answers with its number; older ones show "8.4 or earlier".

<figure class="figura"><svg viewBox="0 0 520 300" role="img" aria-label="Illustration: WaveX start-up screen with the version at the bottom."><rect x="140" y="14" width="240" height="280" rx="24" fill="#1c2430" stroke="#3a4656" stroke-width="3"/><rect x="170" y="40" width="180" height="200" rx="8" fill="#0b1118" stroke="#4b5a6c"/><text x="260" y="120" text-anchor="middle" font-family="sans-serif" font-size="28" font-weight="700" fill="#2eb7ff">WaveX</text><text x="260" y="150" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#9fb0c2">start-up screen</text><text x="260" y="226" text-anchor="middle" font-family="monospace" font-size="12" fill="#6f8296">WaveX 9.0 HX2</text><path d="M400 222h-46" stroke="#9fb0c2" stroke-dasharray="4 4"/><text x="406" y="226" font-family="sans-serif" font-size="13" fill="#9fb0c2">the version</text></svg><figcaption>Illustration, not a photo.</figcaption></figure>

## What each result means {#resultados}

| The radio runs | What to do |
| --- | --- |
| Baofeng stock firmware | you can flash with the [installer](instalar-navegador.html) or `wx.py`, but **there is no way back**: the original cannot be loaded again |
| WaveX (any version) | flash the Hacked Edition over it; channels and Studio stay |
| WaveX 9.0 HX1 or HX2 | it already is the Hacked Edition; for the hx2 languages, send the pack with the [installer](instalar-navegador.html#idioma) |
| Another radio (UV-5R, UV-5R Mini, UV-K5...) | not this one: the file is only for the UV-32 |

> [!PERIGO]
> There is no way back to the stock firmware on the UV-32. If you may want the original back, do not flash.

## Decision helper {#decidir}

<form class="decide" id="decide"><fieldset><legend>Does the label say UV-32?</legend><label><input type="radio" name="tipo" value="sim"> Yes</label><label><input type="radio" name="tipo" value="nao"> No</label><label><input type="radio" name="tipo" value="nsei"> Not sure</label></fieldset><fieldset><legend>What does the start-up screen show?</legend><label><input type="radio" name="fw" value="fab"> No WaveX (stock)</label><label><input type="radio" name="fw" value="wavex"> WaveX</label><label><input type="radio" name="fw" value="hx"> WaveX 9.0 HX1 / HX2</label></fieldset><output id="decide-r" aria-live="polite"></output><div hidden id="decide-respostas"><div data-r="sim|fab" hidden>You can flash, but <strong>there is no way back</strong> to the stock firmware. Read the whole <a href="instalar.html">install page</a> first.</div><div data-r="sim|wavex" hidden>Flash the Hacked Edition over it with the <a href="instalar-navegador.html">installer</a>. Channels and Studio stay.</div><div data-r="sim|hx" hidden>You already run the Hacked Edition. To change channels, use the <a href="canais.html">channel editor</a>.</div><div data-r="*" hidden>Stop here: check the model on the label. The file is only for the UV-32.</div></div></form>
