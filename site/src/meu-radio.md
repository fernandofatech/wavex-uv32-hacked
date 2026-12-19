---
title: Qual é o meu rádio?
description: Como saber se o seu rádio é um Baofeng UV-32, se ele está no firmware de fábrica, no WaveX ou na Hacked Edition, e qual caminho serve para ele.
nav: ferramentas
head: <script type="module" src="js/meu-radio.js"></script>
banner: duo
kicker: Antes de gravar
---
# Qual é o meu rádio?

A Hacked Edition é para o **Baofeng UV-32** (tela colorida grande, GPS e Bluetooth). Antes de gravar, veja em que firmware ele está: **no UV-32 não existe volta ao firmware de fábrica**.

## Passo a passo {#passo-a-passo}

1. Confira o modelo na etiqueta embaixo da bateria: precisa dizer **UV-32**.
2. Ligue o rádio e olhe a tela de abertura. O WaveX mostra a palavra **WaveX**; o firmware de fábrica não mostra.
3. No WaveX, a versão aparece embaixo na tela de abertura e na última linha de <kbd>OK</kbd> › Settings, como **WaveX 9.0 HX1** ou **WaveX 9.0 HX2** (a Hacked Edition) ou só **WaveX 9.0** (o WaveX original).
4. Com o cabo, o [assistente](instalar-navegador.html) também diz a versão: o WaveX 8.5 ou mais novo responde com o número; antes disso aparece "8.4 ou anterior".

<figure class="figura"><svg viewBox="0 0 520 300" role="img" aria-label="Ilustração: tela de abertura do WaveX com a versão embaixo."><rect x="140" y="14" width="240" height="280" rx="24" fill="#1c2430" stroke="#3a4656" stroke-width="3"/><rect x="170" y="40" width="180" height="200" rx="8" fill="#0b1118" stroke="#4b5a6c"/><text x="260" y="120" text-anchor="middle" font-family="sans-serif" font-size="28" font-weight="700" fill="#2eb7ff">WaveX</text><text x="260" y="150" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#9fb0c2">tela de abertura</text><text x="260" y="226" text-anchor="middle" font-family="monospace" font-size="12" fill="#6f8296">WaveX 9.0 HX2</text><path d="M400 222h-46" stroke="#9fb0c2" stroke-dasharray="4 4"/><text x="406" y="226" font-family="sans-serif" font-size="13" fill="#9fb0c2">a versão</text></svg><figcaption>Ilustração, não é foto.</figcaption></figure>

## O que cada resultado quer dizer {#resultados}

| O rádio está em | O que fazer |
| --- | --- |
| Firmware de fábrica da Baofeng | dá para gravar pelo [assistente](instalar-navegador.html) ou pelo `wx.py`, mas **não tem volta**: o original não pode ser regravado |
| WaveX (qualquer versão) | grave a Hacked Edition por cima; canais e Studio continuam |
| WaveX 9.0 HX1 ou HX2 | já é a Hacked Edition; para os idiomas da hx2, mande o pacote pelo [assistente](instalar-navegador.html#idioma) |
| Outro rádio (UV-5R, UV-5R Mini, UV-K5...) | não serve: o arquivo é só para o UV-32 |

> [!PERIGO]
> Não existe volta ao firmware de fábrica no UV-32. Se você pode querer o original de volta, não grave.

## Ajuda para decidir {#decidir}

<form class="decide" id="decide"><fieldset><legend>A etiqueta diz UV-32?</legend><label><input type="radio" name="tipo" value="sim"> Sim</label><label><input type="radio" name="tipo" value="nao"> Não</label><label><input type="radio" name="tipo" value="nsei"> Não sei</label></fieldset><fieldset><legend>O que a tela de abertura mostra?</legend><label><input type="radio" name="fw" value="fab"> Nada de WaveX (fábrica)</label><label><input type="radio" name="fw" value="wavex"> WaveX</label><label><input type="radio" name="fw" value="hx"> WaveX 9.0 HX1 ou HX2</label></fieldset><output id="decide-r" aria-live="polite"></output><div hidden id="decide-respostas"><div data-r="sim|fab" hidden>Dá para gravar, mas <strong>não tem volta</strong> ao firmware de fábrica. Leia a <a href="instalar.html">instalação</a> inteira antes.</div><div data-r="sim|wavex" hidden>Grave a Hacked Edition por cima pelo <a href="instalar-navegador.html">assistente</a>. Canais e Studio continuam.</div><div data-r="sim|hx" hidden>Você já está na Hacked Edition. Para mexer nos canais, use o <a href="canais.html">editor de canais</a>.</div><div data-r="*" hidden>Pare aqui: confira o modelo na etiqueta. O arquivo é só para o UV-32.</div></div></form>
