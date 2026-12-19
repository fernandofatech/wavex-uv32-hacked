---
title: Ajustes
description: Todas as linhas de Settings do UV-32 Hacked Edition, explicadas em português.
group: Recursos
order: 22
---
# Ajustes (Settings)

<kbd>OK</kbd>, grupo **Radio**, linha **6** (Settings). <kbd>▲</kbd> <kbd>▼</kbd> escolhem, <kbd>OK</kbd> ou <kbd>P2</kbd> o próximo valor, <kbd>P1</kbd> o anterior, <kbd>Back</kbd> grava e volta.

<figure><img class="tela" src="../img/telas/ajustes.png" alt="Settings com CTCSS, DCS, Backlight, Speak e Scan" width="240"><figcaption>Settings (ilustração)</figcaption></figure>

| Linha | O que faz |
| --- | --- |
| Bluetooth | página própria: liga e desliga, estado, nome |
| Mode | canais, VFO ou rádio FM |
| Offset | tela do desvio (como segurar <kbd>#</kbd>) |
| Squelch | silenciador, 0 (aberto) a 9 |
| Step | passo do VFO: 5, 6,25, 12,5, 25, 100 kHz |
| Modulation | Auto (AM na aviação, FM no resto), FM larga, FM estreita, AM, USB |
| FM watch | uma chamada no outro lado para o rádio FM |
| Monitor | silenciador sempre aberto |
| Size | letra normal ou grande |
| Colour | tema de cores, ou Studio quando foi mandado um |
| TX power | Low, Mid, High |
| GPS | só nos apps de GPS, ou sempre ligado (o relógio precisa) |
| Zone | fuso horário |
| Saver | economia de bateria: o receptor cochila entre olhadas (o começo de uma chamada pode cortar) |
| Prio | canal prioritário da varredura |
| CTCSS, DCS | tom ou código de recepção e de transmissão do VFO; Ch squelch; Auto detect |
| Light | tempo da luz: 15, 30, 60 s ou sempre |
| Speak | <span class="selo ok">HX</span> voz desligada por padrão; veja abaixo |
| Scan | <span class="selo ok">HX</span> All, Ham, Air, Marine, Walkie, Service, Other |
| Skips | quantos canais estão fora da varredura; <kbd>OK</kbd> traz todos de volta |
| WX alert | escuta o tom de alerta dos canais NOAA (feito para os EUA) |
| Sq | tipo de silenciador: Factory (como o original) ou Classic (só força) |
| Roger | Off, bipe ou MDC ao soltar o PTT |
| MDC ID, Caller ID | o seu ID MDC1200 e mostrar os IDs ouvidos |
| 1750 Hz | tom de 1750 Hz no começo da transmissão |
| Busy lock | não transmite com o canal ocupado |
| Tail cut | elimina caudas |
| VOX | Off, 1 (voz alta) a 5 (voz baixa) |
| Wide RX | recepção de 14-660 e 894-1850 MHz no VFO |
| Audio | nível de recepção |
| TX | On ou Off |
| Chip | só para rádios com o chip 4819 antigo |
| Mic | nível do microfone, 1 a 5 ou Auto |
| Sound | som claro ou clássico |
| Top knob | o botão giratório troca canais ou zonas |
| Beep | bipe das teclas, antes de transmitir, os dois ou nenhum |
| DCS TX | DCS normal ou invertido |
| Brightness | brilho de 5 a 100 % |
| Start-up | volta à tela de abertura do WaveX (aperte duas vezes) |

## Voz em português

A Hacked Edition fala o canal, a frequência e os avisos em português com um pacote de voz opcional (`voz-ptbr.bin`, GPL-3.0, na versão hx-9.0.1). Mande o pacote pelo passo 3 do [assistente](../instalar-navegador.html#voz) ou com `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. Sem ele, Speak não tem o que falar. A voz vem desligada: ligue em <kbd>OK</kbd> › Settings › Speak.

No fim da lista aparece o crédito da edição: `WaveX 9.0 HX por PU2TQF`.
