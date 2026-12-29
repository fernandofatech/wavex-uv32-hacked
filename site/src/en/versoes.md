---
title: Releases
description: History of the UV-32 Hacked Edition on WaveX 9.0, with what changed at each stage and what was tested on a radio.
nav: versoes
banner: duo
kicker: History
layout: timeline
---
# Releases

The files are on the [GitHub releases page](https://github.com/fernandofatech/wavex-uv32-hacked/releases). The code is on the [`hacked`](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked) branch; the `main` branch is the original WaveX 9.0.

| Release | Date | Base | Tested on a radio? |
| --- | --- | --- | --- |
| [hx4 (hx-9.2.2)](#hx4) | 2026-12-28 | WaveX 9.0 | <span class="selo ok">tested on a radio</span> |
| [hx3 (hx-9.2.1)](#hx3) | 2026-12-21 | WaveX 9.0 | <span class="selo ok">tested on a radio</span> |
| [hx2 (hx-9.1.1)](#hx2) | 2026-12-19 | WaveX 9.0 | <span class="selo ok">tested on a radio</span> |
| [hx1 (hx-9.0.1)](#hx1) | 2026-12-19 | WaveX 9.0 | <span class="selo ok">yes, over the cable with wx.py</span>; browser installation <span class="selo beta">beta</span> |

## hx4: dual watch and DTMF {#hx4}

Fixes from WaveX 9.3 brought to the Hacked Edition. The settings format does not change: you can go back to hx-9.2.1 without losing anything.

- **Dual watch:** after hearing the other side, the radio returns to the side you chose. Noise no longer switches sides.
- **DTMF:** digits only show with a real signal, not with noise.
- **File:** `wavex-uv32-9.0-hacked-edition-hx4.bin`, in [release hx-9.2.2](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.2). The `idiomas-hx.lng` pack is the same.

**Tested on a real UV-32** over the cable: all 21 apps, VFO, channels, zones, scan, dual and FM, with channels and zones identical before and after. Each region's lock passed in the emulator and no test transmitted. The dual watch return is still to be heard on air with two stations.

## hx3: amateur region {#hx3}

Tested on the computer, in the emulator (`tools/hxemu.py`, which runs the firmware itself) and **on a real UV-32** (every app, VFO, channels, scan, dual, FM and the four regions saved and read back from the radio's settings page). No test transmitted: each region's lock was checked in the emulator. Everything else is as in hx2.

- **Region** (<kbd>OK</kbd> › Settings, page 9): Brazil (default, 144-148 and 430-440 MHz), ITU R1 (144-146 and 430-440), ITU R2 (144-148, 222-225 and 420-450) and ITU R3 (144-148 and 430-440).
- The lock stays: TX is still only on amateur bands, only the table changes. Receive stays open.
- Changing it asks to confirm: the bottom line shows **Operate only with your licence** and only <kbd>OK</kbd> saves.
- The TX refused screen says **TX only on: ham bands (Region)**.
- Files: `wavex-uv32-9.0-hacked-edition-hx3.bin` and the new `idiomas-hx.lng` pack (the region words), in [release hx-9.2.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.1).

**hx-9.2.1** (2026-12-21) fixes hx-9.2.0 (2026-12-20): picking a region and leaving without <kbd>OK</kbd> through a digit or <kbd>BACK</kbd> left the Region row showing the unsaved pick when page 9 came back. Nothing was saved and the lock followed the right region, but the screen misled. The language pack is the same.

Details in [Transmitting](manual/transmitir.html#regiao).

## hx2: three languages and a transmit screen {#hx2}

Tested on the computer, in an emulator that runs the firmware itself and **on a real UV-32** (every app, VFO, channels, zones, scan and FM).

- **Portuguese, English and Spanish** in <kbd>OK</kbd> › Settings, page 9, Language. The words live in the `idiomas-hx.lng` pack (13 KB, at 0x1F9000); without it the radio shows English. The installer sends the pack right after flashing.
- **20-block meter** with the peak of the last 2 s in yellow.
- **Transmit screen** (ON AIR, TX frequency with the offset, 3:00 limit) and **TX refused with the reason**.
- **Hints line** and **Settings by number** (each digit is a page).
- No key changed its job. TX lock, voice off and no call sign in the firmware stay the same.

**hx-9.1.1** (2026-12-19) carries the same firmware as hx-9.1.0, byte for byte, with a revised language pack: words that came out cut or without their accent on screen (Canai, Botao) and English leftovers in Spanish (TX low). Emulator-tested only. If you already flashed hx-9.1.0, just send the new `idiomas-hx.lng`.

All in [What is new in hx2](manual/novidades-hx2.html). Files: `wavex-uv32-9.0-hacked-edition-hx2.bin` and `idiomas-hx.lng`, in [release hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1).

## hx1: first public release {#hx1}

Everything the Hacked Edition brings together, from December 16 to 19, 2026:

### Bands and transmission

- Transmission only on the Brazilian amateur bands the radio covers: **144-148** and **430-440 MHz**. Airband, marine, services, PMR, FRS and GMRS are receive only. Outside Brazil? The lock is the same everywhere: you are responsible for following your own country's rules and your license privileges.
- **Bands** app (replacing Flappy): 2 m, 70 cm, satellite segments, airband, military airband, marine, PMR446, FRS, radiosondes, weather satellites, VHF and UHF services, with mode and step.
- **Sweep** scans the same Brazilian table; Settings › Scan picks All, Ham, Air, Marine, Walkie, Service or Other.

### Look

- Dark theme with a blue accent, title bars with a thin line.
- **App list** in four groups of six (Radio, Sky &amp; map, Signals, Tools), with icon, name and description. GPS and Settings cannot be hidden.
- **Status bar**: 24 h clock, GPS with satellites, Bluetooth, VOX, signal in words with four bars and battery in percent (green, yellow below 35 %, red below 20 %).
- **Home screen panel**: band with TX ok or RX only, the other side, UTC time and satellites, next pass and a 14-second signal history.
- **Satellites** with a sky map (north up, horizon and 45 degrees).
- Startup with Beethoven's Fifth (V in Morse), twice; roger beep in K.

### New apps

- **CW**: Morse training with a scoreboard; <kbd>P1</kbd> sends DE and the callsign, <kbd>P2</kbd> a CQ, in MCW, inside the bands.
- **Pager**: POCSAG receiver.
- **SOS**: emergency beacon over APRS every minute, armed only with <kbd>OK</kbd>.
- **Hunt** with a fox hunting beep (only with the squelch open) and 3 times faster (32 ms per sweep instead of 104 ms).
- Tetris, Pac-Man, Snake and Flappy were removed to make room.

### Fixes

- FM broadcast: after speech, a beep or a tone the music stayed muted; now it comes back.
- FM search: the 100 kHz neighbor of a strong station no longer counts as a station.
- Home screen chips A and B were shown in the chip's own color (invisible).

### Neutral, with credit

- The firmware carries nobody's callsign. `studio.json` comes without a callsign; the second line (`WaveX 9.0 HX`) takes its place at startup.
- The end of Settings shows `WaveX 9.0 HX por PU2TQF`.
- Portuguese voice prepared, but off by default and without the voice pack in the release.

### Tools

- `tools/wx.py`: flashes through the bootloader (ignoring the K-plug cable echo) and speaks the WaveX link protocol: info, chip backup, channels with zones, Studio, image, theme, satellites and repeaters.
- Test channel over the cable (`!K`, `!H`, `!R`, `!L`) and scripts that open every app on the radio.

**Radio tests:** this release was flashed and customized on a UV-32 with `wx.py`, and the test scripts opened every app and mode through the cable test channel. The browser installation page has not yet been used on a radio.
