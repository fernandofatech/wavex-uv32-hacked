---
title: Preguntas frecuentes
description: Dudas comunes sobre el UV-32 Hacked Edition: vuelta al original, transmisión, licencia, voz, diferencias con WaveX y cómo ayudar.
group: Referencia
order: 32
---
# Preguntas frecuentes

## ¿Se puede volver al firmware de Baofeng?

**No.** El UV-32 no entrega una copia del firmware original y no existe un archivo de fábrica para volver a grabar. Después de grabar, queda en WaveX (cualquier versión).

## ¿Qué cambia con respecto a WaveX?

Bloqueo de transmisión de radioaficionado (Brasil de fábrica, 144-148 y 430-440 MHz; desde la hx3 con elección de región), aspecto limpio y oscuro, lista de apps en cuatro grupos, panel de la pantalla de inicio con historial de la señal y próximo satélite, mapa del cielo en los satélites, apps Bands, CW, Pager y SOS, escaneo por tipo de banda, radio FM que vuelve después de un pitido, Hunt más rápido e inicio con Beethoven. Salieron los juegos. Vea [Versiones](../versoes.html).

## ¿Se pueden habilitar otras bandas?

No. El bloqueo es parte del firmware y ningún ajuste lo desactiva. Desde la hx3 se puede elegir la **región de radioaficionado** (Settings › Región: Brasil, que es el valor de fábrica, o UIT R1, R2 o R3), pero toda región transmite solo en bandas de radioaficionado; solo cambia la tabla. Vea [la región](transmitir.html#regiao). Cada uno opera dentro de su propia licencia.

## ¿Necesito licencia?

Para escuchar, no. Para transmitir, el certificado de operador de radioaficionado y el indicativo de Anatel. La opción "solo recepción" de la instalación deja el radio sin transmitir nunca.

## ¿Dónde pongo mi indicativo?

En el paso 4 del [asistente](../instalar-navegador.html#passo-personalizar), o con `wx.py studio --call`. Queda solo en su radio.

## ¿Y la voz en portugués?

Sí, opcional. El paquete de voz en portugués (`voz-ptbr.bin`, GPL-3.0) está en la versión hx-9.0.1 y se envía al radio en el paso 4 del [asistente](../instalar-navegador.html#voz) o con `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. La voz viene desactivada: actívela en <kbd>OK</kbd> › Settings › Speak.

## ¿Mis canales se conservan?

De un WaveX 8.5+ a la Hacked Edition, sí: canales, zonas, repetidoras y Studio están en el chip de memoria y la grabación no los borra. Desde el firmware de fábrica, no.

## ¿Cómo actualizo los satélites sin terminal? {#satelites}

Con la página [Satélites en el radio](../satelites.html): indique su localizador, la latitud y longitud o use la ubicación del navegador, elija hasta 16 satélites y ella calcula los pases y los graba por el cable, en Chrome o Edge. Su posición no sale del navegador. El `wx.py sat` sigue funcionando, vea [Satélites](satelites.html#atualizar-as-passagens).

## ¿Funciona en el UV-5R, UV-5R Mini o UV-K5?

No, solo en el UV-32. Para el UV-5R Mini existe la [UV-5R Mini Hacked Edition](https://mini.moretes.com/).

## ¿La versión nueva ya se probó en un radio? {#hx2-segura}

Sí. La hx4 (hx-9.2.2), la hx3, la hx2 y la hx1 se probaron en un UV-32 real, además de las pruebas de ordenador y del emulador que ejecuta el propio firmware; mira el [estado de las pruebas](../status.html).

## ¿Por qué el radio sigue en inglés después de la hx2? {#idioma-ingles}

Falta el paquete de idiomas (`idiomas-hx.lng`). Envíalo con el [asistente](../instalar-navegador.html#idioma) o con `python3 tools/wx.py --port PUERTO lang idiomas-hx.lng`, y elígelo en <kbd>OK</kbd> › Settings, página 9, Idioma.
