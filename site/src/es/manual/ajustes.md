---
title: Ajustes
description: Todas las líneas de Settings del UV-32 Hacked Edition, explicadas en español.
group: Funciones
order: 22
---
# Ajustes (Settings)

<kbd>OK</kbd>, grupo **Radio**, línea **6** (Settings). <kbd>▲</kbd> <kbd>▼</kbd> eligen, <kbd>OK</kbd> o <kbd>P2</kbd> el valor siguiente, <kbd>P1</kbd> el anterior, <kbd>Back</kbd> guarda y vuelve.

<figure><img class="tela" src="../img/telas/ajustes.png" alt="Settings con CTCSS, DCS, Backlight, Speak y Scan" width="240"><figcaption>Settings (ilustración)</figcaption></figure>

| Línea | Qué hace |
| --- | --- |
| Bluetooth | página propia: activa y desactiva, estado, nombre |
| Mode | canales, VFO o radio FM |
| Offset | pantalla del desplazamiento (como mantener <kbd>#</kbd>) |
| Squelch | squelch (silenciador), 0 (abierto) a 9 |
| Step | paso del VFO: 5, 6,25, 12,5, 25, 100 kHz |
| Modulation | Auto (AM en aviación, FM en lo demás), FM ancha, FM angosta, AM, USB |
| FM watch | una llamada en el otro lado detiene el radio FM |
| Monitor | squelch siempre abierto |
| Size | letra normal o grande |
| Colour | tema de colores, o Studio cuando se envió uno |
| TX power | Low, Mid, High |
| GPS | solo en las apps de GPS, o siempre encendido (el reloj lo necesita) |
| Zone | huso horario |
| Saver | ahorro de batería: el receptor dormita entre revisiones (el comienzo de una llamada puede cortarse) |
| Prio | canal prioritario del escaneo |
| CTCSS, DCS | tono o código de recepción y de transmisión del VFO; Ch squelch; Auto detect |
| Light | tiempo de la luz: 15, 30, 60 s o siempre |
| Speak | <span class="selo ok">HX</span> voz desactivada por defecto; vea abajo |
| Scan | <span class="selo ok">HX</span> All, Ham, Air, Marine, Walkie, Service, Other |
| Skips | cuántos canales están fuera del escaneo; <kbd>OK</kbd> los trae a todos de vuelta |
| WX alert | escucha el tono de alerta de los canales NOAA (hecho para EE. UU.) |
| Sq | tipo de squelch: Factory (como el original) o Classic (solo intensidad) |
| Roger | Off, pitido o MDC al soltar el PTT |
| MDC ID, Caller ID | su ID MDC1200 y mostrar los ID escuchados |
| 1750 Hz | tono de 1750 Hz al comienzo de la transmisión |
| Busy lock | no transmite con el canal ocupado |
| Tail cut | elimina las colas |
| VOX | Off, 1 (voz fuerte) a 5 (voz baja) |
| Wide RX | recepción de 14-660 y 894-1850 MHz en el VFO |
| Audio | nivel de recepción |
| TX | On u Off |
| Chip | solo para radios con el chip 4819 antiguo |
| Mic | nivel del micrófono, 1 a 5 o Auto |
| Sound | sonido claro o clásico |
| Top knob | la perilla giratoria cambia canales o zonas |
| Beep | pitido de las teclas, antes de transmitir, ambos o ninguno |
| DCS TX | DCS normal o invertido |
| Brightness | brillo de 5 a 100 % |
| Start-up | vuelve a la pantalla de inicio de WaveX (presione dos veces) |

## Voz en portugués

La Hacked Edition anuncia el canal, la frecuencia y los avisos en portugués con un paquete de voz opcional (`voz-ptbr.bin`, GPL-3.0, en la versión hx-9.0.1). Envíe el paquete en el paso 4 del [asistente](../instalar-navegador.html#voz) o con `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. Sin él, Speak no tiene nada que decir. La voz viene desactivada: actívela en <kbd>OK</kbd> › Settings › Speak.

Al final de la lista aparece el crédito de la edición: `WaveX 9.0 HX por PU2TQF`.
