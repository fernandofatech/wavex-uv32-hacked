---
title: Transmitir
description: El bloqueo de transmisión de la Hacked Edition del UV-32 (solo 144-148 y 430-440 MHz), potencia, desplazamiento de repetidora, tonos CTCSS y DCS, 1750 Hz, roger y mensajes de rechazo.
group: Uso diario
order: 14
---
# Transmitir

Mantenga el <kbd>PTT</kbd> y hable; suéltelo para escuchar. La línea del nombre se pone roja con la potencia y el tiempo restante: cada transmisión dura como máximo 3 minutos (`3 min limit`).

## Dónde transmite <span class="selo ok">HX</span>

Solo en **144 a 148 MHz** y **430 a 440 MHz**, las bandas de radioaficionado de Brasil que cubre el UV-32. La verificación se hace en la frecuencia que realmente sale, ya con el desplazamiento de la repetidora. Aviación, marina, servicios, PMR, FRS y todo lo demás son **solo recepción**: el PTT muestra `No TX here` y el panel inferior dice `RX only`.

El WaveX original permite transmitir también en 222-225 MHz, 420-450 MHz y GMRS. La Hacked Edition quita eso, a propósito, y ningún ajuste lo devuelve.

¿Fuera de Brasil? El bloqueo es el mismo en todas partes: usted es responsable de cumplir las reglas de su país y los privilegios de su licencia.

> [!NOTA]
> Transmitir requiere el certificado de operador de radioaficionado y el indicativo de Anatel.

## Potencia

Mantenga <kbd>P2</kbd>: Low, Mid, High. O Settings › TX power. Con la batería casi vacía el radio usa Low.

## Repetidoras

Mantenga <kbd>#</kbd> para la pantalla del desplazamiento. Escriba en kHz (600, 5000), <kbd>▲</kbd> para +, <kbd>▼</kbd> para −, <kbd>OK</kbd> guarda. La pantalla muestra la frecuencia de recepción y la de transmisión. Cada canal guarda su desplazamiento; en el VFO, sin nada escrito, el plan de bandas propone uno. Verifíquelo siempre en la pantalla.

<figure><img class="tela" src="../img/telas/offset.png" alt="Pantalla Offset con -0.600 MHz, TX 145.700 y tono 67.0" width="240"><figcaption>Desplazamiento (ilustración)</figcaption></figure>

Mantenga <kbd>Back</kbd> para el **reverso** (`REV`): escuchar la entrada de la repetidora.

**Tono automático:** mientras escucha una repetidora, WaveX lee el tono CTCSS que ella envía y usa ese tono en la transmisión (`A88.5` en la línea de detalle).

## Tonos

Settings › **CTCSS** o **DCS**: tono de recepción y de transmisión en líneas separadas. Escriba <kbd>8</kbd><kbd>8</kbd><kbd>5</kbd> para 88,5 Hz, <kbd>#</kbd> lo desactiva. Un canal usa su propio tono.

## Otros

| Ajuste | Hace |
| --- | --- |
| 1750 Hz | tono de medio segundo al comienzo de cada transmisión |
| Roger | `K` en Morse (HX), pitido o ID MDC1200 al soltar el PTT |
| Busy lock | no transmite con señal en el canal |
| VOX | transmite con la voz (1 a 5) |
| Tail cut | elimina la cola al soltar |
| TX = Off | el radio nunca transmite |

## Cuando no transmite

| Mensaje | Por qué |
| --- | --- |
| `No TX here` | fuera de 144-148 y 430-440 MHz (ya con el desplazamiento), o canal solo de escucha |
| `TX off: Settings > TX` | Settings › TX está en Off |
| `TX locked: this build` | firmware grabado como solo recepción |
| `Busy` | bloqueo por ocupado activado y hay señal |
| `3 min limit` | suelte y presione de nuevo |
