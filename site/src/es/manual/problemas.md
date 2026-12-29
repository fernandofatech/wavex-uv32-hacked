---
title: Problemas
description: Qué hacer cuando el UV-32 con la Hacked Edition no transmite, queda mudo, no aparece en la computadora o la grabación se detiene a la mitad.
group: Referencia
order: 31
---
# Problemas

## Transmisión

| Qué pasa | Qué hacer |
| --- | --- |
| `No TX here` | fuera de las bandas de radioaficionado de la región elegida en Settings › Región (Brasil de fábrica: 144-148 y 430-440 MHz, ya con el desplazamiento), o canal solo de escucha. En la Hacked Edition, GMRS, PMR, FRS y aviación son solo recepción |
| `TX off: Settings > TX` | Settings › TX = On |
| `TX locked: this build` | se grabó como solo recepción: grabe de nuevo sin esa opción |
| `Busy` | bloqueo por ocupado: espere o desactívelo en Settings › Busy lock |
| `3 min limit` | suelte y presione el PTT de nuevo |
| Transmite solo | un audífono o adaptador en el conector puede cerrar el PTT. Use un adaptador solo de 3,5 mm, o Settings › TX = Off |

## Recepción

| Qué pasa | Qué hacer |
| --- | --- |
| Sin sonido | quite el cable de programación (el altavoz queda mudo con él), suba el volumen, baje el squelch con <kbd>P1</kbd> |
| `TSQ` en la línea de detalle | el squelch espera un tono: Settings › CTCSS o DCS, recepción en Off (<kbd>#</kbd>) |
| La frecuencia no entra | escriba seis números. Sin Wide RX, el VFO va de 100 a 600 MHz |
| El escaneo salta canales | Settings › Skips, <kbd>OK</kbd>; revise Settings › Scan y la zona |
| La doble escucha no cambia | necesita el squelch por encima de 0 y los lados en frecuencias diferentes |
| `No offset here` al mantener Back | el reverso necesita un desplazamiento: mantenga <kbd>#</kbd> |
| Sin reloj | Settings › GPS = Always y espere el fix |
| Satellites dice `No passes loaded` | envíe los pases por el cable ([Satélites](satelites.html)) |

## Teclas y pantalla

| Qué pasa | Qué hacer |
| --- | --- |
| `Locked: hold *` | mantenga <kbd>*</kbd> |
| La pantalla queda oscura después de una tecla | el primer toque solo enciende la luz (Settings › Light) |

## Computadora

| Qué pasa | Qué hacer |
| --- | --- |
| La página no encuentra el radio | Chrome o Edge en una computadora, CHIRP cerrado, cable hasta el fondo, otro puerto USB, driver CH340. Desactive el Bluetooth del radio si está emparejado |
| El respaldo no empieza | necesita WaveX 8.5 o más reciente, radio en la pantalla de inicio. El firmware de fábrica no hace respaldo |
| La grabación se detuvo a la mitad | apague y encienda el radio y grabe de nuevo: el cargador nunca se borra |
| El radio no enciende después de grabar | apáguelo, espere, enciéndalo sin ninguna tecla y grabe de nuevo por el cable |

¿Nada de esto? Abra un [reporte en GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues) con lo que aparece en la pantalla y el registro de la página de instalación.
