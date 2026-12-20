---
title: Troubleshooting
description: What to do when the UV-32 with the Hacked Edition does not transmit, stays silent, does not show up on the computer or flashing stops halfway.
group: Reference
order: 31
---
# Troubleshooting

## Transmission

| What happens | What to do |
| --- | --- |
| `No TX here` | outside the amateur bands of the region chosen in Settings › Region (Brazil by default: 144-148 and 430-440 MHz, offset included), or a receive-only channel. In the Hacked Edition, GMRS, PMR, FRS and airband are receive only |
| `TX off: Settings > TX` | Settings › TX = On |
| `TX locked: this build` | it was flashed as receive only: flash again without that option |
| `Busy` | busy lock: wait, or turn it off in Settings › Busy lock |
| `3 min limit` | release and press PTT again |
| Transmits by itself | an earphone or adapter in the jack can key the PTT. Use a plain 3.5 mm adapter, or Settings › TX = Off |

## Reception

| What happens | What to do |
| --- | --- |
| No sound | unplug the programming cable (the speaker stays muted with it), turn up the volume, lower the squelch with <kbd>P1</kbd> |
| `TSQ` on the detail line | the squelch is waiting for a tone: Settings › CTCSS or DCS, receive set to Off (<kbd>#</kbd>) |
| The frequency does not go in | type six digits. Without Wide RX, the VFO goes from 100 to 600 MHz |
| The scan skips channels | Settings › Skips, <kbd>OK</kbd>; check Settings › Scan and the zone |
| Dual watch does not switch | it needs squelch above 0 and sides on different frequencies |
| `No offset here` when holding Back | reverse needs an offset: hold <kbd>#</kbd> |
| No clock | Settings › GPS = Always and wait for the fix |
| Satellites says `No passes loaded` | send the passes over the cable ([Satellites](satelites.html)) |

## Keys and screen

| What happens | What to do |
| --- | --- |
| `Locked: hold *` | hold <kbd>*</kbd> |
| The screen stays dark after a key press | the first press only turns on the backlight (Settings › Light) |

## Computer

| What happens | What to do |
| --- | --- |
| The page does not find the radio | Chrome or Edge on a computer, CHIRP closed, cable all the way in, another USB port, CH340 driver. Turn off the radio's Bluetooth if it is paired |
| The backup does not start | it needs WaveX 8.5 or newer, radio on the home screen. The factory firmware cannot be backed up |
| Flashing stopped halfway | turn the radio off and on and flash again: the bootloader is never erased |
| The radio does not turn on after flashing | turn it off, wait, turn it on without holding any key and flash again over the cable |

None of the above? Open a [GitHub issue](https://github.com/fernandofatech/wavex-uv32-hacked/issues) with what shows on the screen and the log from the installation page.
