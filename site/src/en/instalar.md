---
title: Install
description: How to install the WaveX Hacked Edition on the Baofeng UV-32: warning that there is no way back to stock, backup, flashing from the browser or with wx.py, customization and release files.
nav: instalar
banner: uv32
kicker: Installation
---
# Install

> [!PERIGO]
> **There is no way back to the factory firmware on the UV-32.** The radio does not hand over a copy of the original firmware and there is no Baofeng file to flash back. Once flashed, it stays on WaveX (you can flash any WaveX or Hacked Edition version again). If you might want the original back, **do not flash**. Use at your own risk.

The radio's update bootloader (the first 4 KB) is never touched. That is why an interrupted flash can simply be repeated over the cable.

## What you need

- a **Baofeng UV-32** (this model only);
- the two-pin Kenwood-type **programming cable** with a CH340 chip (the same one used with CHIRP);
- **Chrome or Edge on a computer** (Windows, Mac or Linux), or Python 3 with pyserial.

## Two ways

| Way | For whom |
| --- | --- |
| [From the browser](instalar-navegador.html) <span class="selo beta">beta</span> | assistant with backup, flashing and customization. Nothing to install |
| [From the terminal, with wx.py](#pelo-terminal-com-wx-py) | the tool that already flashed and customized the test radio |

## Before flashing

1. **Backup.** If the radio already runs WaveX 8.5 or newer, copy the whole memory chip (step 1 of the assistant, or `wx.py backup`). Channels, zones, repeaters and Studio live there and are not erased by flashing, but the backup makes sure.
2. **Factory firmware?** It cannot be backed up. Its channels do not carry over to WaveX: export them with CHIRP if you want to keep them.
3. Close CHIRP and any program using the port. Charged battery.

## Flash

No special mode and no key to hold: with the radio on and the cable plugged in, the page (or `wx.py`) sends the update request over and over. The bootloader only answers right after the radio powers on, so if it does not respond within a few seconds, **turn the radio off, wait two seconds and turn it on again, normally**. Flashing takes about 15 seconds. When the radio shows a frequency, unplug the cable (with it plugged in the speaker stays muted).

### From the terminal, with wx.py

```
pip install pyserial pillow
python3 tools/wx.py --port PORTA backup backup-uv32.bin        # só com WaveX 8.5+
python3 tools/wx.py --port PORTA flash wavex-uv32-9.0-hacked-edition-hx1.bin
python3 tools/wx.py --port PORTA studio studio.json --call SEUINDICATIVO
python3 tools/wx.py --port PORTA picture boot.png
python3 tools/wx.py --port PORTA voice voz-ptbr.bin             # opcional: voz em português
```

`--listen-only` on `flash` writes a radio that never transmits. The port is `COM3` or similar on Windows, `/dev/cu.usbserial-...` on Mac and `/dev/ttyUSB0` on Linux. In the commands above, `PORTA` is your port and `SEUINDICATIVO` your callsign; the comments say "WaveX 8.5+ only" and "optional: Portuguese voice".

## After flashing

1. The radio plays the opening of Beethoven's Fifth: three short notes and a long one, V in Morse.
2. Send your callsign (step 4 of the assistant, or `wx.py studio --call`).
3. Read about the [keys](manual/teclas.html) and the [home screen](manual/tela-inicial.html).

## Updating later

Flash the new version the same way, over the cable. Channels and Studio stay. Without a cable, the WaveX [Link app](manual/bluetooth.html) updates over Bluetooth.

## Going back

To the Baofeng firmware: **you can't**. For the original WaveX, use the [WaveX project flasher](ferramenta/index.html) (in English, GPL-3.0, published here unchanged).

## Release files {#downloads}

The newest release is **[hx-9.2.0](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.0)** (hx3, amateur region; tested on the computer and in the emulator, not yet on a radio), with the `idiomas-hx.lng` language pack (`wx.py lang` or the installer). The one tested on a radio is [hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1) (hx2). Before it came hx-9.0.1; the others are on the [releases page](https://github.com/fernandofatech/wavex-uv32-hacked/releases).

| File | What it is |
| --- | --- |
| `wavex-uv32-9.0-hacked-edition-hx1.bin` | the firmware (`wx.py flash` or the assistant) |
| `studio.json` | colors, sounds and the second startup line, **without a callsign** (`wx.py studio --call`) |
| `boot.png` | the startup image (`wx.py picture`) |
| `voz-ptbr.bin` | optional: the Portuguese voice (`wx.py voice` or step 4 of the assistant); turn it on in <kbd>OK</kbd> › Settings › Speak |
| `LICENSE` | GPL-3.0 |
| `SHA256SUMS` | SHA-256 checksums (`shasum -a 256 -c SHA256SUMS`) |

The complete source code is in the [repository](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked), branch `hacked`.
