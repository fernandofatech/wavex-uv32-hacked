---
title: Frequently asked questions
description: Common questions about the UV-32 Hacked Edition: going back to stock, transmitting, license, voice, differences from WaveX and how to help.
group: Reference
order: 32
---
# Frequently asked questions

## Can I go back to the Baofeng firmware?

**No.** The UV-32 does not hand over a copy of the original firmware and there is no factory file to flash back. Once flashed, it stays on WaveX (any version).

## What changes compared to WaveX?

Brazilian transmit lock (144-148 and 430-440 MHz only), clean dark look, app list in four groups, home screen panel with signal history and next satellite, sky map for satellites, Bands, CW, Pager and SOS apps, scanning by band type, FM radio that comes back after a beep, faster Hunt and a startup with Beethoven. The games were removed. See [Releases](../versoes.html).

## Can other bands be unlocked?

No. The lock is part of the firmware and no setting changes it. Anyone who needs the US bands can use the original WaveX. Outside Brazil? The lock is the same everywhere: you are responsible for following your own country's rules and your license privileges.

## Do I need a license?

To listen, no. To transmit, you need the amateur radio operator certificate and the callsign issued by Anatel. The "receive only" installation option leaves the radio unable to ever transmit.

## Where do I put my callsign?

In step 3 of the [assistant](../instalar-navegador.html#passo-personalizar), or with `wx.py studio --call`. It stays only on your radio.

## What about the Portuguese voice?

Yes, optional. The Portuguese voice pack (`voz-ptbr.bin`, GPL-3.0) is in release hx-9.0.1 and goes to the radio in step 3 of the [assistant](../instalar-navegador.html#voz) or with `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. The voice comes turned off: turn it on in <kbd>OK</kbd> › Settings › Speak.

## Do my channels carry over?

From WaveX 8.5+ to the Hacked Edition, yes: channels, zones, repeaters and Studio live in the memory chip and are not erased by flashing. From the factory firmware, no.

## Does it work on the UV-5R, UV-5R Mini or UV-K5?

No, only on the UV-32. For the UV-5R Mini there is the [UV-5R Mini Hacked Edition](https://mini.moretes.com/).
