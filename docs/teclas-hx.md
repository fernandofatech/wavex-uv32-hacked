# Teclas do UV-32 Hacked Edition (hx2, versão hx-9.1.1)

A hx2 aproxima o UV-32 do Baofeng UV-5R Mini Hacked Edition sem copiar o teclado dele: o UV-32 tem OK, Back,
P1, P2, ▲ ▼, `*`, `#`, os dígitos, o botão giratório e dois botões laterais, e não tem MENU, A/B, V/M nem F.
A regra é a mesma do Mini (uma tecla faz a mesma coisa em toda tela, segurar faz a segunda coisa, Back
sempre volta), e as teclas são as do WaveX, que já seguiam essa regra.

**Nenhuma função antiga saiu e nenhuma tecla mudou de lugar.** A hx2 só acrescenta o que está marcado como
novo nas tabelas abaixo.

## Tela inicial

| Tecla | Toque | Segurar (0,7 s) |
| --- | --- | --- |
| OK | Apps (lista numerada, 1 a 6 em cada página) | |
| Back | No VFO, sem nada digitado: próximo passo. Varrendo canais: pula o canal daqui em diante | Reverso (escuta a entrada da repetidora) |
| `*` | Troca o lado, A ⇄ B (também sai do rádio FM) | Trava e destrava as teclas |
| `#` | Varredura liga e desliga | Digitar o desvio da repetidora |
| P1 / P2 | Squelch menos / mais | P1: escuta dupla. P2: potência de TX |
| ▲ ▼ | Canal ou passo seguinte / anterior (varrendo: segue já) | repete |
| 0-9 | Digita a frequência (VFO) ou o número do canal | |
| Lateral de cima (a primeira abaixo do PTT) | Canais ⇄ VFO | Menu de canais (buscar, salvar, renomear, zonas) |
| Lateral de baixo | Rádio FM liga e desliga | O que o Studio mandar |
| Botão giratório | Canal ou passo; com "Top knob: Zones", troca a zona | |
| PTT | Transmite (só em 144-148 e 430-440 MHz) | |

O Studio continua podendo dar outro trabalho aos botões laterais, como antes.

## O que a hx2 acrescenta (antes → agora)

| Onde | Antes (hx1) | Agora (hx2) |
| --- | --- | --- |
| Settings, dígitos | não faziam nada (fora a linha MDC ID) | **novo:** cada dígito é uma página de cinco linhas: 1 = linhas 1 a 5, 2 = 6 a 10 ... 9 = 41 a 45, 0 = 46 em diante. Na linha MDC ID os dígitos continuam digitando o ID |
| Settings, nova linha | | **novo:** Language (Idioma), primeira linha da página 9: PT-BR, EN, ES. OK ou P2 avança, P1 volta. Todas as palavras mudam na hora |
| PTT segurado na tela inicial | o cartão mostrava "TX low 2:58" ou "No TX here" | igual no cartão, e **novo:** o painel de baixo vira a tela de transmissão (ON AIR, frequência de TX já com o desvio, limite de 3:00; potência e tempo que resta ficam no cartão) ou a tela de TX recusado, com o motivo por extenso e as faixas permitidas |
| Medidor do cartão | 12 blocos | **novo:** 20 blocos como no Mini (S9 no 12º), cai um bloco por leitura (fica estável), pico dos últimos 2 s em amarelo; no ar, a barra fica toda vermelha (o tempo que resta está no cartão) |
| Última linha do painel | "Ready", "On air", "Scanning" | **novo:** barra de dicas: "OK Apps  # Scan" parado, "Scan  Back: skip" varrendo; com sinal continua "Signal S9 T88.5" |

## Motivos do TX recusado

Mostrados no painel de baixo enquanto o PTT está apertado: "CAN'T TRANSMIT" em vermelho e o motivo.

| Motivo | Quando |
| --- | --- |
| Channel busy | Busy lock ligado e alguém falando no canal |
| Alert ended | o PTT só encerrou o alerta de tempo |
| 3 min limit | os 3 minutos deste aperto acabaram; solte e aperte de novo |
| FM radio mode | o rádio está no modo FM broadcast |
| Listen-only chan. | o canal está marcado como só escuta |
| Outside the bands | a frequência de TX (já com o desvio) está fora de 144-148 e 430-440 MHz |

"TX off" e "TX locked" continuam aparecendo como antes, no cartão: com o TX desligado o PTT nem é lido.

## Por que não há MENU + dígito como no Mini

O UV-32 não tem tecla MENU, e OK já abre os Apps numerados (um dígito abre o app da página). O caminho rápido
de Settings ficou sendo o dígito por página. Os ajustes rápidos que no Mini vêm de dígito segurado já existem
no UV-32 como tecla segurada: P1 (escuta dupla), P2 (potência), `#` (desvio), Back (reverso), `*` (trava).
Dígito segurado na tela inicial não virou atalho: ali os dígitos digitam frequência e canal, e mudar isso
mudaria um hábito sem ganho e sem espaço (a hx2 deixa cerca de 120 bytes livres no firmware).

## O que precisa ser testado no rádio

- Settings > Language (página 9) muda tudo para PT-BR, EN e ES com o pacote `idiomas-hx.lng` gravado
  (`python3 tools/wx.py --port PORTA lang idiomas-hx.lng`); sem o pacote, tudo fica em inglês.
- O rádio desliga normalmente pela chave depois de navegar nos menus em português (o chip de memória
  volta a dormir 50 ms depois da última palavra lida).
- PTT em 146.520 (ON AIR, barra toda vermelha, tempo que resta no cartão) e em 450.000 (CAN'T TRANSMIT, Outside the bands, nada
  transmite).
- Medidor com sinal real: estável, o pico amarelo some depois de 2 s.
- Dígitos em Settings pulam de página; na linha MDC ID ainda digitam o ID.
