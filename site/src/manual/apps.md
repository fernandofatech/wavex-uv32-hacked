---
title: Apps
description: Os apps do UV-32 Hacked Edition em quatro grupos (Radio, Sky & map, Signals, Tools): o que cada um faz e as teclas de cada um.
group: Recursos
order: 20
---
# Apps

<kbd>OK</kbd> na tela inicial abre a lista de apps em **quatro grupos de seis** <span class="selo ok">HX</span>. <kbd>▲</kbd> <kbd>▼</kbd> andam, <kbd>P1</kbd> <kbd>P2</kbd> (ou <kbd>0</kbd>) trocam de grupo, <kbd>1</kbd> a <kbd>6</kbd> abrem direto, <kbd>Back</kbd> sai de qualquer app.

<div class="telas">
<figure><img class="tela" src="../img/telas/menu_radio.png" alt="Grupo Radio"><figcaption>Radio, 1/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_ceu.png" alt="Grupo Sky and map"><figcaption>Sky &amp; map, 2/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_sinais.png" alt="Grupo Signals"><figcaption>Signals, 3/4</figcaption></figure>
<figure><img class="tela" src="../img/telas/menu_ferramentas.png" alt="Grupo Tools"><figcaption>Tools, 4/4</figcaption></figure>
</div>

## Radio

| App | O que faz |
| --- | --- |
| Scan | liga a varredura ([Varredura](varredura.html)) |
| Scope | espectro em volta da frequência, em barras e cascata. <kbd>▲</kbd> <kbd>▼</kbd> movem, <kbd>P1</kbd> <kbd>P2</kbd> mudam a largura, <kbd>OK</kbd> vai ouvir o pico |
| FM radio | o rádio FM comercial ([Lados A e B, rádio FM](lados-e-fm.html)) |
| Dual watch | liga e desliga a escuta dos dois lados |
| Repeaters | as cinco repetidoras mais perto pelo GPS, com desvio, tom, distância e direção. A lista vai pelo cabo. <kbd>OK</kbd> sintoniza |
| Settings | todos os ajustes ([Ajustes](ajustes.html)) |

## Sky & map

| App | O que faz |
| --- | --- |
| Satellites | próximas passagens, mapa do céu e Doppler ([Satélites](satelites.html)) |
| GPS | fix, satélites, posição, altitude, velocidade, rumo e hora. <kbd>P2</kbd> digita a sua posição à mão |
| Compass | rumo do GPS (só aponta andando) |
| APRS | farol de posição APRS. <kbd>#</kbd> digita o indicativo, <kbd>P1</kbd> <kbd>P2</kbd> o SSID, <kbd>OK</kbd> manda agora, <kbd>▲</kbd> <kbd>▼</kbd> o intervalo. Transmite: só com licença e dentro das faixas |
| Waypoints | seis lugares salvos com distância e direção. <kbd>P2</kbd> salva onde você está |
| Sweep | varre uma faixa inteira e lista os sinais achados |

## Signals

| App | O que faz |
| --- | --- |
| S-meter | ponteiro grande com pico e dBm; <kbd>OK</kbd> guarda a leitura para comparar antenas |
| Hunt | caça à raposa: força de uma frequência em dBm, grande, com pico. <span class="selo ok">HX</span> bipe que sobe com o sinal (só com o silenciador aberto) |
| CW | <span class="selo ok">HX</span> treino de Morse com placar. <kbd>P1</kbd> manda `DE` e o seu indicativo, <kbd>P2</kbd> um `CQ`, como MCW (tom de 700 Hz em FM), só nas faixas permitidas |
| Text | mensagens curtas entre rádios com WaveX, com confirmação de entrega. Sem nada digitado, <kbd>OK</kbd> manda a sua posição |
| Pager | <span class="selo ok">HX</span> recebe mensagens POCSAG |
| DTMF | cada tecla manda o seu tom DTMF; mostra os dígitos ouvidos |

## Tools

| App | O que faz |
| --- | --- |
| Bands | <span class="selo ok">HX</span> leva o VFO para uma faixa brasileira, com modo e passo ([Canais e VFO](canais-e-vfo.html#bands)) |
| Counter | lê a frequência (e o tom) de um rádio transmitindo perto; <kbd>OK</kbd> copia para o VFO |
| Timer | cronômetro (<kbd>OK</kbd>, <kbd>*</kbd> zera) e contagem regressiva (<kbd>#</kbd>, <kbd>▲</kbd> <kbd>▼</kbd> minutos) |
| Tools | registro do que foi ouvido, treino de Morse de ouvido, teste de antena, registradores do chip, checagem do rádio e o link com o site |
| SOS | <span class="selo ok">HX</span> farol de emergência, veja abaixo |

## SOS <span class="selo ok">HX</span>

Um farol de emergência: com o SOS ativo, o rádio manda a cada minuto um pacote APRS com a sua posição e o texto `SOS EMERGENCY - NEED HELP`, e a tela mostra a contagem e a posição. **Só arma se você apertar <kbd>OK</kbd> dentro do app.** Precisa do indicativo no APRS e de posição (GPS ou digitada). Ele transmite, dentro das faixas de radioamador. Use só numa emergência de verdade.

Os jogos do WaveX (Tetris, Pac-Man, Snake e Flappy) saíram da Hacked Edition para dar lugar ao Bands, ao CW e ao Pager.
