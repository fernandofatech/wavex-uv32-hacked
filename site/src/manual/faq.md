---
title: Perguntas frequentes
description: Dúvidas comuns sobre o UV-32 Hacked Edition: volta ao original, transmissão, licença, voz, diferenças para o WaveX e como ajudar.
group: Referência
order: 32
---
# Perguntas frequentes

## Dá para voltar ao firmware da Baofeng?

**Não.** O UV-32 não entrega uma cópia do firmware original e não existe arquivo de fábrica para regravar. Depois de gravar, ele fica no WaveX (qualquer versão).

## O que muda em relação ao WaveX?

Trava de transmissão de radioamador (Brasil de fábrica, 144-148 e 430-440 MHz; desde a hx3 com escolha de região), visual limpo e escuro, lista de apps em quatro grupos, painel da tela inicial com histórico do sinal e próximo satélite, mapa do céu nos satélites, apps Bands, CW, Pager e SOS, varredura por tipo de faixa, rádio FM que volta depois de um bipe, Hunt mais rápido e abertura com Beethoven. Saíram os jogos. Veja [Versões](../versoes.html).

## Dá para liberar outras faixas?

Não. A trava faz parte do firmware e nenhum ajuste a desliga. Desde a hx3 dá para escolher a **região de radioamador** (Settings › Região: Brasil, que é o padrão, UIT R1, R2 ou R3), mas toda região transmite só em faixas de radioamador; só muda a tabela. Veja [a região](transmitir.html#regiao). Cada um opera dentro da própria licença.

## Preciso de licença?

Para ouvir, não. Para transmitir, o certificado de operador de radioamador e o indicativo da Anatel. A opção "só recepção" da instalação deixa o rádio sem transmitir nunca.

## Onde ponho o meu indicativo?

No passo 4 do [assistente](../instalar-navegador.html#passo-personalizar), ou com `wx.py studio --call`. Ele fica só no seu rádio.

## E a voz em português?

Sim, opcional. O pacote de voz em português (`voz-ptbr.bin`, GPL-3.0) está na versão hx-9.0.1 e vai para o rádio no passo 4 do [assistente](../instalar-navegador.html#voz) ou com `python3 tools/wx.py --port PORTA voice voz-ptbr.bin`. A voz vem desligada: ligue em <kbd>OK</kbd> › Settings › Speak.

## Meus canais passam?

De um WaveX 8.5+ para a Hacked Edition, sim: canais, zonas, repetidoras e Studio ficam no chip de memória e não são apagados pela gravação. Do firmware de fábrica, não.

## Como atualizo os satélites sem terminal? {#satelites}

Pela página [Satélites no rádio](../satelites.html): você informa o localizador, a latitude e longitude ou usa a localização do navegador, escolhe até 16 satélites e ela calcula as passagens e grava pelo cabo, no Chrome ou no Edge. A posição não sai do seu navegador. O `wx.py sat` continua funcionando, veja [Satélites](satelites.html#atualizar-as-passagens).

## Funciona no UV-5R, UV-5R Mini ou UV-K5?

Não, só no UV-32. Para o UV-5R Mini existe a [UV-5R Mini Hacked Edition](https://mini.moretes.com/).

## A versão nova já foi testada num rádio? {#hx2-segura}

Sim. A hx4 (hx-9.2.2), a hx3, a hx2 e a hx1 foram testadas num UV-32 de verdade, além dos testes de computador e do emulador que roda o próprio firmware; veja o [status dos testes](../status.html).

## Por que o rádio continua em inglês depois da hx2? {#idioma-ingles}

Falta o pacote de idiomas (`idiomas-hx.lng`). Mande pelo [assistente](../instalar-navegador.html#idioma) ou com `python3 tools/wx.py --port PORTA lang idiomas-hx.lng`, e escolha em <kbd>OK</kbd> › Settings, página 9, Idioma.
