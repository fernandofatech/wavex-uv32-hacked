---
title: Transmitir
description: El bloqueo de transmisión de la Hacked Edition del UV-32 (solo bandas de radioaficionado de la región elegida, Brasil de fábrica: 144-148 y 430-440 MHz), potencia, desplazamiento de repetidora, tonos CTCSS y DCS, 1750 Hz, roger y mensajes de rechazo.
group: Uso diario
order: 14
---
# Transmitir

Mantenga el <kbd>PTT</kbd> y hable; suéltelo para escuchar. La línea del nombre se pone roja con la potencia y el tiempo restante: cada transmisión dura como máximo 3 minutos (`3 min limit`).

## Dónde transmite <span class="selo ok">HX</span>

Solo en bandas de radioaficionado, las de la **región** elegida en <kbd>OK</kbd> › Settings › **Región** (desde la hx3). De fábrica la región es **Brasil**: **144 a 148 MHz** y **430 a 440 MHz**. La verificación se hace en la frecuencia que realmente sale, ya con el desplazamiento de la repetidora. Aviación, marina, servicios, PMR, FRS y todo lo demás son **solo recepción**: el PTT muestra `No TX here` y el panel inferior dice `RX only`.

El WaveX original permite también GMRS y la banda de fábrica. La Hacked Edition se queda en las bandas de radioaficionado de la región elegida, a propósito: GMRS y la banda de fábrica nunca vuelven.

### Región de radioaficionado (hx3) {#regiao}

El bloqueo no se quita: el radio sigue transmitiendo solo dentro de bandas de radioaficionado. **Región** solo cambia la tabla. La recepción sigue libre.

| Región | Transmite en |
| --- | --- |
| Brasil (de fábrica) | 144-148 y 430-440 MHz |
| UIT R1 (Europa, África) | 144-146 y 430-440 MHz |
| UIT R2 (Américas) | 144-148, 222-225 y 420-450 MHz |
| UIT R3 (Asia, Oceanía) | 144-148 y 430-440 MHz |

Para cambiarla: <kbd>OK</kbd> › Settings, página 9 (tecla <kbd>9</kbd>), fila **Región**. <kbd>P2</kbd> o <kbd>P1</kbd> eligen; la línea de abajo muestra, en naranja, **Opere solo segun su licencia**. <kbd>OK</kbd> confirma y graba. Salir de la fila sin <kbd>OK</kbd> deja la región anterior. La verificación vale también para CW, DTMF, APRS y satélites. 50-54 MHz no entra: el UV-32 no transmite ahí.

No existe región, menú ni contraseña que habilite transmitir fuera de bandas de radioaficionado, y la banda de fábrica de WaveX nunca se ofrece. **Cada uno opera dentro de su propia licencia.**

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
| `No TX here` | fuera de las bandas de radioaficionado de la región elegida (ya con el desplazamiento), o canal solo de escucha |
| `TX off: Settings > TX` | Settings › TX está en Off |
| `TX locked: this build` | firmware grabado como solo recepción |
| `Busy` | bloqueo por ocupado activado y hay señal |
| `3 min limit` | suelte y presione de nuevo |
