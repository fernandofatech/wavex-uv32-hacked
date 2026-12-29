---
title: Settings
description: Every Settings line of the UV-32 Hacked Edition, explained.
group: Features
order: 22
---
# Settings

<kbd>OK</kbd>, **Radio** group, line **6** (Settings). <kbd>▲</kbd> <kbd>▼</kbd> choose, <kbd>OK</kbd> or <kbd>P2</kbd> the next value, <kbd>P1</kbd> the previous one, <kbd>Back</kbd> saves and goes back.

<figure><img class="tela" src="../img/telas/ajustes.png" alt="Settings with CTCSS, DCS, Backlight, Speak and Scan" width="240"><figcaption>Settings (illustration)</figcaption></figure>

| Line | What it does |
| --- | --- |
| Bluetooth | its own page: on and off, status, name |
| Mode | channels, VFO or FM radio |
| Offset | offset screen (like holding <kbd>#</kbd>) |
| Squelch | squelch, 0 (open) to 9 |
| Step | VFO step: 5, 6.25, 12.5, 25, 100 kHz |
| Modulation | Auto (AM on airband, FM elsewhere), wide FM, narrow FM, AM, USB |
| FM watch | a call on the other side stops the FM radio |
| Monitor | squelch always open |
| Size | normal or large font |
| Colour | color theme, or Studio when one was sent |
| TX power | Low, Mid, High |
| GPS | only in the GPS apps, or always on (the clock needs it) |
| Zone | time zone |
| Saver | battery saver: the receiver dozes between checks (the start of a call may be cut) |
| Prio | scan priority channel |
| CTCSS, DCS | VFO receive and transmit tone or code; Ch squelch; Auto detect |
| Light | backlight time: 15, 30, 60 s or always |
| Speak | <span class="selo ok">HX</span> voice off by default; see below |
| Scan | <span class="selo ok">HX</span> All, Ham, Air, Marine, Walkie, Service, Other |
| Skips | how many channels are left out of the scan; <kbd>OK</kbd> brings them all back |
| WX alert | listens for the alert tone on the NOAA channels (made for the USA) |
| Sq | squelch type: Factory (like the original) or Classic (signal strength only) |
| Roger | Off, beep or MDC when PTT is released |
| MDC ID, Caller ID | your MDC1200 ID and showing the IDs heard |
| 1750 Hz | 1750 Hz tone at the start of the transmission |
| Busy lock | does not transmit when the channel is busy |
| Tail cut | removes squelch tails |
| VOX | Off, 1 (loud voice) to 5 (quiet voice) |
| Wide RX | receive on 14-660 and 894-1850 MHz in VFO |
| Audio | receive level |
| TX | On or Off |
| Chip | only for radios with the old 4819 chip |
| Mic | microphone level, 1 to 5 or Auto |
| Sound | clear or classic sound |
| Top knob | the rotary knob changes channels or zones |
| Beep | key beep, beep before transmitting, both or none |
| DCS TX | normal or inverted DCS |
| Brightness | brightness from 5 to 100 % |
| Start-up | goes back to the WaveX startup screen (press twice) |

## Portuguese voice

The Hacked Edition announces the channel, the frequency and warnings in Portuguese with an optional voice pack (`voz-ptbr.bin`, GPL-3.0, in release hx-9.0.1). Send the pack through step 4 of the [assistant](../instalar-navegador.html#voz) or with `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. Without it, Speak has nothing to say. The voice comes turned off: turn it on in <kbd>OK</kbd> › Settings › Speak.

At the end of the list you see the edition credit: `WaveX 9.0 HX por PU2TQF`.
