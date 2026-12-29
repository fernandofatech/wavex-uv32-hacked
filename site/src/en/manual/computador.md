---
title: Computer and Studio
description: Cable, memory chip backup, channel list, repeaters, Studio (callsign, colors, sounds) and startup image of the UV-32 Hacked Edition, from the browser or with wx.py.
group: Features
order: 23
---
# Computer and Studio

Everything goes over the two-pin **programming cable** (Kenwood type, the same one used with CHIRP, CH340 chip), with the radio **turned on normally, on the home screen**. From WaveX 8.5 on, the radio answers by itself. The speaker stays muted while the cable is plugged in. Close CHIRP first.

## From the browser

The [installation assistant](../instalar-navegador.html) (Chrome or Edge on a computer) makes the backup, flashes the firmware and customizes the callsign and the startup image. Nothing leaves your computer.

The WaveX project pages also work with the Hacked Edition, because the cable protocol is the same: [My radio](https://wavexradio.com/radio) (channels, log, backup), [channel editor](https://wavexradio.com/channels), [Repeaters](https://wavexradio.com/repeaters), [Satellites](https://wavexradio.com/satellites) and [Studio](https://wavexradio.com/studio). They belong to the original project.

## From the terminal: tools/wx.py

The repository includes `tools/wx.py` (Python 3 and pyserial; `picture` needs Pillow).

| Command | What for |
| --- | --- |
| `wx.py --port PORTA info` | version, chip, what is in each memory area |
| `wx.py --port PORTA backup backup.bin` | full copy of the memory chip (2 MB) |
| `wx.py --port PORTA flash firmware.bin` | flashes the firmware through the bootloader (see [Install](../instalar.html)) |
| `wx.py --port PORTA channels canais.csv --zones "A,B"` | channel list (CHIRP CSV) with zones |
| `wx.py --port PORTA studio studio.json --call SEUINDICATIVO` | Studio: callsign, second line, colors, startup tune, roger beep |
| `wx.py --port PORTA picture boot.png` | startup image (240 × 320) |
| `wx.py --port PORTA theme 5` | picks the theme (5 = Studio) |
| `wx.py --port PORTA sat satelites.json` | satellite passes |
| `wx.py --port PORTA repeaters repetidoras.csv` | repeater list (call, rx, tx, tone, lat, lon) |

`PORTA` is your serial port and `SEUINDICATIVO` your callsign. On Windows the port is `COM3` or similar; on Mac, `/dev/cu.usbserial-...`; on Linux, `/dev/ttyUSB0`.

## Studio

Studio is a small block in the memory chip with:

- **your callsign** (up to 11 characters) and a **second line** (up to 23), on the startup screen and on the home screen panel;
- the theme's **18 colors**;
- the **startup tune** (up to 16 notes), the **roger beep** (up to 8) and the message **ringtone** (up to 8);
- the station ID reminder every so many minutes;
- what the two side keys do.

The release `studio.json` comes **without a callsign**: everyone writes their own. It stays only on your radio.

## Startup image

A 240 × 320 image in RGB565, shown at power on. The release one (`boot.png`) shows the edition name, the Beethoven tune (V in Morse) and the bands. You can send your own.

<figure><img class="tela" src="../img/telas/abertura.png" alt="Startup image: UV-32, HX Hacked Edition, V in Morse, apps and TX bands 144-148 and 430-440 MHz" width="240"><figcaption>The Hacked Edition startup image</figcaption></figure>
