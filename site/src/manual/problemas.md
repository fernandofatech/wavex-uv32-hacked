---
title: Problemas
description: O que fazer quando o UV-32 com a Hacked Edition não transmite, fica mudo, não aparece no computador ou a gravação para no meio.
group: Referência
order: 31
---
# Problemas

## Transmissão

| O que acontece | O que fazer |
| --- | --- |
| `No TX here` | fora das faixas de radioamador da região escolhida em Settings › Região (Brasil de fábrica: 144-148 e 430-440 MHz, já com o desvio), ou canal só de escuta. Na Hacked Edition, GMRS, PMR, FRS e aviação são só recepção |
| `TX off: Settings > TX` | Settings › TX = On |
| `TX locked: this build` | foi gravado como só recepção: grave de novo sem essa opção |
| `Busy` | trava de ocupado: espere ou desligue em Settings › Busy lock |
| `3 min limit` | solte e aperte o PTT de novo |
| Transmite sozinho | um fone ou adaptador no conector pode fechar o PTT. Use um adaptador só de 3,5 mm, ou Settings › TX = Off |

## Recepção

| O que acontece | O que fazer |
| --- | --- |
| Sem som | tire o cabo de programação (o alto-falante fica mudo com ele), aumente o volume, baixe o silenciador com <kbd>P1</kbd> |
| `TSQ` na linha de detalhe | o silenciador espera um tom: Settings › CTCSS ou DCS, recepção em Off (<kbd>#</kbd>) |
| A frequência não entra | digite seis números. Sem Wide RX, o VFO vai de 100 a 600 MHz |
| A varredura pula canais | Settings › Skips, <kbd>OK</kbd>; confira Settings › Scan e a zona |
| Dual watch não troca | precisa de silenciador acima de 0 e lados em frequências diferentes |
| `No offset here` ao segurar Back | o reverso precisa de um desvio: segure <kbd>#</kbd> |
| Sem relógio | Settings › GPS = Always e espere o fix |
| Satellites diz `No passes loaded` | mande as passagens pelo cabo ([Satélites](satelites.html)) |

## Teclas e tela

| O que acontece | O que fazer |
| --- | --- |
| `Locked: hold *` | segure <kbd>*</kbd> |
| A tela fica escura depois de uma tecla | o primeiro toque só acende a luz (Settings › Light) |

## Computador

| O que acontece | O que fazer |
| --- | --- |
| A página não acha o rádio | Chrome ou Edge num computador, CHIRP fechado, cabo até o fim, outra porta USB, driver CH340. Desligue o Bluetooth do rádio se estiver pareado |
| O backup não começa | precisa de WaveX 8.5 ou mais novo, rádio na tela inicial. O firmware de fábrica não faz backup |
| A gravação parou no meio | desligue e ligue o rádio e grave de novo: o carregador nunca é apagado |
| O rádio não liga depois de gravar | desligue, espere, ligue sem tecla nenhuma e grave de novo pelo cabo |

Nada disso? Abra um [relato no GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues) com o que aparece na tela e o registro da página de instalação.
