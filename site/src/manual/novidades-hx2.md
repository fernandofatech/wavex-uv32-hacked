---
title: Novidades da hx2
description: O que a hx2 (hx-9.1.1) do UV-32 Hacked Edition acrescenta: português, inglês e espanhol, medidor de 20 blocos com pico, tela de transmissão, TX recusado com o motivo, barra de dicas e Settings por número.
group: Uso diário
order: 16
---
# Novidades da hx2 <span class="selo teste">hx2</span>

> [!AVISO]
> A hx2 foi testada no computador e num emulador que roda o próprio firmware, **ainda não num rádio**. Se você não quer ser o primeiro, fique na hx1, que foi testada num UV-32.

Nenhuma tecla mudou de função e nenhuma função antiga saiu. A trava de transmissão (144-148 e 430-440 MHz), a voz desligada de fábrica e o firmware sem indicativo de ninguém continuam iguais.

## Português, inglês e espanhol {#idioma}

<kbd>OK</kbd> › Settings, página 9 (tecla <kbd>9</kbd>), primeira linha, **Idioma**: PT-BR, EN ou ES. <kbd>OK</kbd> ou <kbd>P2</kbd> avança, <kbd>P1</kbd> volta, e todas as palavras mudam na hora.

As palavras em português e espanhol ficam num **pacote à parte** na memória do rádio (`idiomas-hx.lng`, 13 KB, em 0x1F9000). **Sem o pacote, o rádio mostra inglês.** O [assistente pelo navegador](../instalar-navegador.html#idioma) manda o pacote logo depois de gravar; pelo terminal: `python3 tools/wx.py --port PORTA lang idiomas-hx.lng`.

<div class="telas"><figure><img class="tela" src="../img/telas/hx2-pt-7-settings-language.png" alt="Settings, página 9, com a linha Idioma" width="240"><figcaption>Idioma</figcaption></figure><figure><img class="tela" src="../img/telas/hx2-pt-1-home.png" alt="Tela inicial em português" width="240"><figcaption>Tela inicial</figcaption></figure></div>

## Medidor de 20 blocos com pico {#medidor}

O medidor do cartão tem **20 blocos** (S9 no 12º), como no UV-5R Mini Hacked Edition. Ele cai um bloco por leitura, então fica estável, e o **pico dos últimos 2 s** aparece em amarelo.

<div class="telas"><figure><img class="tela" src="../img/telas/hx2-pt-2-signal-peak.png" alt="Medidor com o pico em amarelo" width="240"><figcaption>Sinal e pico</figcaption></figure></div>

## Tela de transmissão {#tx}

Com o PTT apertado, o painel de baixo vira a tela de transmissão: **NO AR**, a frequência de TX (já com o desvio) e o limite de **3:00**. A potência e o tempo que resta continuam no cartão, e o medidor fica todo vermelho.

<div class="telas"><figure><img class="tela" src="../img/telas/hx2-pt-3-on-air.png" alt="Tela de transmissão NO AR" width="240"><figcaption>NO AR</figcaption></figure></div>

## TX recusado com o motivo {#tx-recusado}

Quando o rádio não transmite, o painel diz **NAO TRANSMITE** em vermelho e o motivo, com as faixas permitidas:

| Motivo | Quando |
| --- | --- |
| canal ocupado | busy lock ligado e alguém falando no canal |
| fim do alerta | o PTT só encerrou o alerta de tempo |
| limite de 3 min | os 3 minutos deste aperto acabaram; solte e aperte de novo |
| modo rádio FM | o rádio está no rádio FM |
| canal só escuta | o canal está marcado como só escuta |
| fora das faixas | a frequência de TX (já com o desvio) está fora de 144-148 e 430-440 MHz |

<div class="telas"><figure><img class="tela" src="../img/telas/hx2-pt-4-tx-refused.png" alt="TX recusado: fora das faixas" width="240"><figcaption>NAO TRANSMITE</figcaption></figure></div>

## Barra de dicas e Settings por número {#dicas}

A última linha do painel virou uma **barra de dicas**: "OK Apps  # Scan" parado, "Scan  Back: skip" varrendo; com sinal continua mostrando o sinal e o tom.

Em Settings, **cada dígito é uma página** de cinco linhas: <kbd>1</kbd> = linhas 1 a 5, <kbd>2</kbd> = 6 a 10 ... <kbd>9</kbd> = 41 a 45, <kbd>0</kbd> = 46 em diante. Na linha MDC ID os dígitos continuam digitando o ID.

<div class="telas"><figure><img class="tela" src="../img/telas/hx2-pt-5-apps.png" alt="Lista de apps" width="240"><figcaption>Apps</figcaption></figure><figure><img class="tela" src="../img/telas/hx2-pt-6-settings.png" alt="Settings" width="240"><figcaption>Settings</figcaption></figure></div>

## O que testar num rádio {#testar}

- Settings › Idioma muda tudo para PT-BR, EN e ES com o pacote gravado; sem o pacote, tudo fica em inglês.
- O rádio desliga normalmente pela chave depois de navegar nos menus em português.
- PTT em 146.520 (NO AR) e em 450.000 (NAO TRANSMITE, fora das faixas, nada sai no ar).
- Medidor estável com sinal real; o pico amarelo some depois de 2 s.
- Dígitos em Settings pulam de página; na linha MDC ID ainda digitam o ID.

Arquivos na [versão hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1); lista completa das teclas em [docs/teclas-hx.md](https://github.com/fernandofatech/wavex-uv32-hacked/blob/hacked/docs/teclas-hx.md).
