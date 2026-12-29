---
title: Versões
description: Histórico do UV-32 Hacked Edition sobre o WaveX 9.0, com o que mudou em cada etapa e o que foi testado num rádio.
nav: versoes
banner: duo
kicker: Histórico
layout: timeline
---
# Versões

Os arquivos ficam na [página de versões do GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/releases). O código está no ramo [`hacked`](https://github.com/fernandofatech/wavex-uv32-hacked/tree/hacked); o ramo `main` é o WaveX 9.0 original.

| Versão | Data | Base | Testada num rádio? |
| --- | --- | --- | --- |
| [hx4 (hx-9.2.2)](#hx4) | 28/12/2026 | WaveX 9.0 | <span class="selo ok">testada num rádio</span> |
| [hx3 (hx-9.2.1)](#hx3) | 21/12/2026 | WaveX 9.0 | <span class="selo ok">testada num rádio</span> |
| [hx2 (hx-9.1.1)](#hx2) | 19/12/2026 | WaveX 9.0 | <span class="selo ok">testado num rádio</span> |
| [hx1 (hx-9.0.1)](#hx1) | 19/12/2026 | WaveX 9.0 | <span class="selo ok">sim, pelo cabo com o wx.py</span>; instalação pelo navegador <span class="selo beta">beta</span> |

## hx4: dual watch e DTMF {#hx4}

Correções do WaveX 9.3 trazidas para a Hacked Edition. O formato das configurações não muda: dá para voltar para a hx-9.2.1 sem perder nada.

- **Dual watch:** depois de ouvir o outro lado, o rádio volta sozinho para o lado que você escolheu. Ruído não troca mais de lado.
- **DTMF:** os dígitos só aparecem com sinal de verdade, não com ruído.
- **Arquivo:** `wavex-uv32-9.0-hacked-edition-hx4.bin`, na [versão hx-9.2.2](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.2). O pacote `idiomas-hx.lng` é o mesmo.

**Testada num UV-32 de verdade**, pelo cabo: os 21 apps, VFO, canais, zonas, varredura, dual e FM, com canais e zonas iguais antes e depois. A trava de cada região passou no emulador e nenhum teste transmitiu. Falta ouvir no ar a volta do dual watch com duas estações.

## hx3: região de radioamador {#hx3}

Testada no computador, no emulador (`tools/hxemu.py`, que roda o próprio firmware) e **num UV-32 de verdade** (todos os apps, VFO, canais, varredura, dual, FM e as quatro regiões gravadas e conferidas na página de ajustes do rádio). Nenhum teste transmitiu: a trava de cada região foi conferida no emulador. O resto é igual à hx2.

- **Região** (<kbd>OK</kbd> › Settings, página 9): Brasil (padrão, 144-148 e 430-440 MHz), UIT R1 (144-146 e 430-440), UIT R2 (144-148, 222-225 e 420-450) e UIT R3 (144-148 e 430-440).
- A trava não sai: o TX continua só em faixas de radioamador, só muda a tabela. A recepção continua livre.
- Trocar pede confirmação: a linha de baixo mostra **Opere so dentro da sua licenca** e só o <kbd>OK</kbd> grava.
- A tela de TX recusado diz **TX apenas: faixas da Região**.
- Arquivos: `wavex-uv32-9.0-hacked-edition-hx3.bin` e o pacote `idiomas-hx.lng` novo (as palavras da região), na [versão hx-9.2.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.2.1).

A **hx-9.2.1** (21/12/2026) corrige a hx-9.2.0 (20/12/2026): escolher uma região e sair sem <kbd>OK</kbd> por um dígito ou pelo <kbd>BACK</kbd> deixava a linha Região mostrando a escolha não gravada quando a página 9 voltava. Nada era gravado e a trava seguia a região certa, mas a tela enganava. O pacote de idiomas é o mesmo.

Detalhes em [Transmitir](manual/transmitir.html#regiao).

## hx2: três idiomas e tela de transmissão {#hx2}

Testada no computador, num emulador que roda o próprio firmware e **num UV-32 de verdade** (todos os apps, VFO, canais, zonas, varredura e FM).

- **Português, inglês e espanhol** em <kbd>OK</kbd> › Settings, página 9, Idioma. As palavras ficam no pacote `idiomas-hx.lng` (13 KB, em 0x1F9000); sem ele o rádio mostra inglês. O assistente manda o pacote logo depois de gravar.
- **Medidor de 20 blocos** com o pico dos últimos 2 s em amarelo.
- **Tela de transmissão** (NO AR, frequência de TX com o desvio, limite de 3:00) e **TX recusado com o motivo**.
- **Barra de dicas** e **Settings por número** (cada dígito é uma página).
- Nenhuma tecla mudou de função. Trava de TX, voz desligada e firmware sem indicativo continuam iguais.

A **hx-9.1.1** (19/12/2026) traz o mesmo firmware da hx-9.1.0, byte a byte, com o pacote de idiomas revisto: palavras que saíam cortadas ou sem acento na tela (Canai, Botao) e sobras em inglês no espanhol (TX low). Testada só no emulador. Quem já gravou a hx-9.1.0 só precisa mandar o `idiomas-hx.lng` novo.

Tudo em [Novidades da hx2](manual/novidades-hx2.html). Arquivos: `wavex-uv32-9.0-hacked-edition-hx2.bin` e `idiomas-hx.lng`, na [versão hx-9.1.1](https://github.com/fernandofatech/wavex-uv32-hacked/releases/tag/hx-9.1.1).

## hx1: primeira versão pública {#hx1}

Tudo o que a Hacked Edition junta, de 16 a 19 de dezembro de 2026:

### Faixas e transmissão

- Transmissão só nas faixas de radioamador do Brasil que o rádio cobre: **144-148** e **430-440 MHz**. Aviação, marítimo, serviços, PMR, FRS e GMRS são só recepção.
- App **Bands** (no lugar do Flappy): 2 m, 70 cm, segmentos de satélite, aviação, aviação militar, marítimo, PMR446, FRS, radiossondas, satélites meteorológicos, serviços VHF e UHF, com modo e passo.
- **Sweep** varre a mesma tabela brasileira; Settings › Scan escolhe All, Ham, Air, Marine, Walkie, Service ou Other.

### Visual

- Tema escuro com um acento azul, barras de título com um traço fino.
- **Lista de apps** em quatro grupos de seis (Radio, Sky &amp; map, Signals, Tools), com ícone, nome e descrição. GPS e Settings não podem ser escondidos.
- **Barra de status**: relógio 24 h, GPS com satélites, Bluetooth, VOX, sinal em palavras com quatro barras e bateria em porcentagem (verde, amarela abaixo de 35 %, vermelha abaixo de 20 %).
- **Painel da tela inicial**: faixa com TX ok ou RX only, o outro lado, hora UTC e satélites, próxima passagem e histórico do sinal de 14 segundos.
- **Satélites** com mapa do céu (norte para cima, horizonte e 45 graus).
- Abertura com a Quinta de Beethoven (V em Morse), duas vezes; roger em K.

### Apps novos

- **CW**: treino de Morse com placar; <kbd>P1</kbd> manda DE e o indicativo, <kbd>P2</kbd> um CQ, em MCW, dentro das faixas.
- **Pager**: receptor POCSAG.
- **SOS**: farol de emergência por APRS a cada minuto, só armado com <kbd>OK</kbd>.
- **Hunt** com bipe de caça à raposa (só com o silenciador aberto) e 3 vezes mais rápido (32 ms por volta em vez de 104 ms).
- Saíram Tetris, Pac-Man, Snake e Flappy, para caber.

### Correções

- Rádio FM: depois de uma fala, um bipe ou um tom a música ficava muda; agora volta.
- Busca de FM: a vizinha de 100 kHz de uma estação forte não conta mais como estação.
- Chips A e B da tela inicial apareciam na cor do próprio chip (invisíveis).

### Neutro e com crédito

- O firmware não traz indicativo de ninguém. O `studio.json` vem sem indicativo; a segunda linha (`WaveX 9.0 HX`) toma o lugar na abertura.
- O fim de Settings mostra `WaveX 9.0 HX por PU2TQF`.
- Voz em português preparada, mas desligada por padrão e sem o pacote de voz na versão.

### Ferramentas

- `tools/wx.py`: grava pelo carregador (ignorando o eco do cabo K-plug) e fala o link do WaveX: info, backup do chip, canais com zonas, Studio, imagem, tema, satélites e repetidoras.
- Canal de teste pelo cabo (`!K`, `!H`, `!R`, `!L`) e scripts que abrem todos os apps no rádio.

**Testes no rádio:** a versão foi gravada e personalizada num UV-32 pelo `wx.py`, e os scripts de teste abriram todos os apps e modos pelo canal de teste do cabo. A página de instalação pelo navegador ainda não foi usada num rádio.
