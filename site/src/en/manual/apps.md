---
title: Apps
description: The UV-32 Hacked Edition apps in four groups (Radio, Sky & map, Signals, Tools): what each one does and its keys.
group: Features
order: 20
---
# Apps

<kbd>OK</kbd> on the home screen opens the app list in **four groups of six** <span class="selo ok">HX</span>. <kbd>▲</kbd> <kbd>▼</kbd> move, <kbd>P1</kbd> <kbd>P2</kbd> (or <kbd>0</kbd>) switch groups, <kbd>1</kbd> to <kbd>6</kbd> open directly, <kbd>Back</kbd> leaves any app.

<div class="telas">
<figure><img class="tela" src="../img/telas/menu_radio.png" alt="Radio group"><figcaption>Radio, 1/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_ceu.png" alt="Sky and map group"><figcaption>Sky &amp; map, 2/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_sinais.png" alt="Signals group"><figcaption>Signals, 3/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_ferramentas.png" alt="Tools group"><figcaption>Tools, 4/4</figcaption></figure>
</div>

## Radio

| App | What it does |
| --- | --- |
| Scan | starts scanning ([Scanning](varredura.html)) |
| Scope | spectrum around the frequency, in bars and waterfall. <kbd>▲</kbd> <kbd>▼</kbd> move, <kbd>P1</kbd> <kbd>P2</kbd> change the width, <kbd>OK</kbd> goes to listen to the peak |
| FM radio | the FM broadcast radio ([Sides A and B, FM radio](lados-e-fm.html)) |
| Dual watch | turns listening on both sides on and off |
| Repeaters | the five nearest repeaters by GPS, with offset, tone, distance and direction. The list is loaded over the cable. <kbd>OK</kbd> tunes |
| Settings | all settings ([Settings](ajustes.html)) |

## Sky & map

| App | What it does |
| --- | --- |
| Satellites | next passes, sky map and Doppler ([Satellites](satelites.html)) |
| GPS | fix, satellites, position, altitude, speed, heading and time. <kbd>P2</kbd> lets you type your position by hand |
| Compass | GPS heading (only points while moving) |
| APRS | APRS position beacon. <kbd>#</kbd> types the callsign, <kbd>P1</kbd> <kbd>P2</kbd> the SSID, <kbd>OK</kbd> sends now, <kbd>▲</kbd> <kbd>▼</kbd> the interval. It transmits: only with a license and inside the bands |
| Waypoints | six saved places with distance and direction. <kbd>P2</kbd> saves where you are |
| Sweep | scans a whole band and lists the signals found |

## Signals

| App | What it does |
| --- | --- |
| S-meter | large needle with peak and dBm; <kbd>OK</kbd> stores the reading to compare antennas |
| Hunt | fox hunting: strength of a frequency in dBm, large, with peak. <span class="selo ok">HX</span> beep that rises with the signal (only with the squelch open) |
| CW | <span class="selo ok">HX</span> Morse training with a scoreboard. <kbd>P1</kbd> sends `DE` and your callsign, <kbd>P2</kbd> a `CQ`, as MCW (700 Hz tone on FM), only on the allowed bands |
| Text | short messages between radios running WaveX, with delivery confirmation. With nothing typed, <kbd>OK</kbd> sends your position |
| Pager | <span class="selo ok">HX</span> receives POCSAG messages |
| DTMF | each key sends its DTMF tone; shows the digits heard |

## Tools

| App | What it does |
| --- | --- |
| Bands | <span class="selo ok">HX</span> takes the VFO to a Brazilian band, with mode and step ([Channels and VFO](canais-e-vfo.html#bands)) |
| Counter | reads the frequency (and tone) of a radio transmitting nearby; <kbd>OK</kbd> copies it to the VFO |
| Timer | stopwatch (<kbd>OK</kbd>, <kbd>*</kbd> resets) and countdown (<kbd>#</kbd>, <kbd>▲</kbd> <kbd>▼</kbd> minutes) |
| Tools | log of what was heard, Morse ear training, antenna test, chip registers, radio check and the link with the website |
| SOS | <span class="selo ok">HX</span> emergency beacon, see below |

## SOS <span class="selo ok">HX</span>

An emergency beacon: with SOS active, the radio sends an APRS packet every minute with your position and the text `SOS EMERGENCY - NEED HELP`, and the screen shows the count and the position. **It only arms if you press <kbd>OK</kbd> inside the app.** It needs the callsign set in APRS and a position (GPS or typed). It transmits, inside the amateur bands. Use it only in a real emergency.

The WaveX games (Tetris, Pac-Man, Snake and Flappy) were removed from the Hacked Edition to make room for Bands, CW and Pager.
