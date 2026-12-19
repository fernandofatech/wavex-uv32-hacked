---
title: Transmitting
description: The UV-32 Hacked Edition transmit lock (144-148 and 430-440 MHz only), power, repeater offset, CTCSS and DCS tones, 1750 Hz, roger beep and refusal messages.
group: Daily use
order: 14
---
# Transmitting

Hold <kbd>PTT</kbd> and talk; release to listen. The name line turns red with the power and the time left: each transmission lasts at most 3 minutes (`3 min limit`).

## Where it transmits <span class="selo ok">HX</span>

Only on **144 to 148 MHz** and **430 to 440 MHz**, the Brazilian amateur bands the UV-32 covers. The check is made on the frequency actually transmitted, with the repeater offset already applied. Airband, marine, services, PMR, FRS and everything else are **receive only**: PTT shows `No TX here` and the bottom panel says `RX only`.

The original WaveX also allows transmitting on 222-225 MHz, 420-450 MHz and GMRS. The Hacked Edition removes that on purpose, and no setting brings it back. Outside Brazil? The lock is the same everywhere: you are responsible for following your own country's rules and your license privileges.

> [!NOTA]
> Transmitting requires the amateur radio operator certificate and the callsign issued by Anatel.

## Power

Hold <kbd>P2</kbd>: Low, Mid, High. Or Settings › TX power. With the battery nearly empty the radio uses Low.

## Repeaters

Hold <kbd>#</kbd> for the offset screen. Type it in kHz (600, 5000), <kbd>▲</kbd> for +, <kbd>▼</kbd> for −, <kbd>OK</kbd> saves. The screen shows the receive and transmit frequencies. Each channel keeps its own offset; in VFO, with nothing typed, the band plan suggests one. Always check it on the screen.

<figure><img class="tela" src="../img/telas/offset.png" alt="Offset screen with -0.600 MHz, TX 145.700 and tone 67.0" width="240"><figcaption>Offset (illustration)</figcaption></figure>

Hold <kbd>Back</kbd> for **reverse** (`REV`): listen to the repeater input.

**Automatic tone:** while you listen to a repeater, WaveX reads the CTCSS tone it sends and uses that tone when transmitting (`A88.5` on the detail line).

## Tones

Settings › **CTCSS** or **DCS**: receive and transmit tone on separate lines. Type <kbd>8</kbd><kbd>8</kbd><kbd>5</kbd> for 88.5 Hz, <kbd>#</kbd> turns it off. A channel uses its own tone.

## Other

| Setting | Does |
| --- | --- |
| 1750 Hz | half-second tone at the start of each transmission |
| Roger | `K` in Morse (HX), beep or MDC1200 ID when PTT is released |
| Busy lock | does not transmit with a signal on the channel |
| VOX | transmits on voice (1 to 5) |
| Tail cut | clears the squelch tail on release |
| TX = Off | the radio never transmits |

## When it does not transmit

| Message | Why |
| --- | --- |
| `No TX here` | outside 144-148 and 430-440 MHz (offset included), or a receive-only channel |
| `TX off: Settings > TX` | Settings › TX is Off |
| `TX locked: this build` | firmware flashed as receive only |
| `Busy` | busy lock on and there is a signal |
| `3 min limit` | release and press again |
