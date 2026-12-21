---
title: Satélites no rádio
description: Carregue no UV-32 as passagens dos satélites de radioamador sobre a sua região, pelo navegador e sem terminal. A posição fica só no seu navegador.
nav: ferramentas
head: <script type="module" src="js/satelites-uv32.js"></script>
banner: uv32
kicker: Satélites no navegador
wide: true
---
# Satélites no rádio <span class="selo ok">testada num rádio</span>

Esta página faz o que o `python3 tools/wx.py --port PORTA sat satelites.json` faz, sem terminal: você diz onde está, escolhe os satélites, ela calcula as passagens dos próximos dias e grava no rádio pelo cabo. Depois é só abrir o app **Satellites** (veja o [manual de satélites](manual/satelites.html)). Voltar para o [Início](index.html) · outros firmwares em [firmware.moretes.com](https://firmware.moretes.com).

> [!NOTA]
> **A sua posição não sai deste navegador.** A conta das passagens é feita aqui, no seu computador. Nada vai para servidor nenhum: a única coisa que a página baixa da internet são os TLEs (as órbitas), que são iguais para todo mundo. O localizador e as escolhas ficam guardados só neste navegador, para a próxima vez, e o botão **Esquecer** apaga.

> [!TESTE]
> **Testada num UV-32.** O arquivo que ela gera é idêntico, byte a byte, ao do `wx.py sat` (há um teste automático que confere). Gravado num rádio com a mesma rotina de escrita desta página, ele foi lido de volta idêntico, e o app Satellites e o painel da tela inicial mostram as passagens. Ela só escreve na área de satélites (0x1A8000): canais, firmware e idiomas não são tocados.

<div id="sat-sem-serial" class="aviso nota" hidden><p>Este navegador não fala com o cabo: dá para calcular e baixar o arquivo, mas para gravar use o Chrome ou o Edge num computador.</p></div>

## 1. Onde você está {#posicao}

Use **um** dos jeitos: o localizador (4 ou 6 letras, como GH64 ou GH64hd), a latitude e a longitude em graus (sul e oeste negativos), ou o botão que pede a localização ao navegador. A altitude é opcional.

<div class="ed-barra"><label>Localizador <input type="text" id="sat-loc" size="8" maxlength="6" autocomplete="off" spellcheck="false" placeholder="GH64hd"></label><label>Latitude <input type="text" id="sat-lat" size="10" inputmode="decimal" placeholder="-15.8"></label><label>Longitude <input type="text" id="sat-lon" size="10" inputmode="decimal" placeholder="-47.9"></label><label>Altitude (m) <input type="text" id="sat-alt" size="6" inputmode="numeric" placeholder="0"></label></div>
<div class="ed-barra"><button type="button" class="botao" id="sat-gps">Usar minha localização</button><button type="button" class="botao" id="sat-esquecer">Esquecer</button></div>
<p class="msg" id="sat-pos-msg" aria-live="polite"></p>
<p id="sat-pos-ok"></p>

## 2. Satélites {#satelites}

Já vêm marcados os mesmos do exemplo do `wx.py`. O rádio guarda até **16**. Descida é onde você escuta; subida e tom são para transmitir pelo satélite (vazio quer dizer só recepção). O nome vai para a tela do rádio, com até 7 letras. Confira as frequências antes de transmitir: satélite muda de modo e sai do ar.

<div class="ed-resumo"><span id="sat-conta"></span></div>
<p class="msg" id="sat-msg-lista" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>Usar</th><th>Nome</th><th>Descida (MHz)</th><th>Subida (MHz)</th><th>Tom (Hz)</th><th>Modo de recepção</th><th>NORAD</th><th>Observação</th></tr></thead><tbody id="sat-linhas"></tbody></table></div>

## 3. Órbitas (TLEs) {#tles}

A página busca os TLEs direto no [CelesTrak](https://celestrak.org/) (grupo de radioamador). Se ele não responder, usa a cópia deste site, que é atualizada todo dia. TLE vale por poucos dias: quanto mais novo, mais certa a passagem.

<p class="msg" id="sat-tle" aria-live="polite"></p>
<div class="ed-barra"><button type="button" class="botao" id="sat-tle-de-novo">Buscar de novo</button></div>

## 4. Passagens {#passagens}

Os padrões são os do `wx.py`: 10 dias e 5 graus de elevação mínima. O rádio guarda até 890 passagens.

<div class="ed-barra"><label>Dias <input type="text" id="sat-dias" size="4" inputmode="numeric" value="10"></label><label>Elevação mínima (graus) <input type="text" id="sat-minel" size="4" inputmode="numeric" value="5"></label><button type="button" class="botao principal" id="sat-calcular" disabled>Calcular passagens</button></div>
<p class="msg" id="sat-msg-calc" aria-live="polite"></p>
<div class="ed-resumo" id="sat-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>Quando (hora local)</th><th>Satélite</th><th>Elevação máx.</th><th>Duração</th><th>Nasce e se põe</th><th>Descida / subida</th></tr></thead><tbody id="sat-passagens"><tr><td colspan="6" class="ed-vazio">Calcule para ver as próximas passagens.</td></tr></tbody></table></div>

## 5. Gravar no rádio {#gravar}

Rádio ligado na tela inicial, com a Hacked Edition e o cabo de programação. A página grava na área de satélites, lê de volta, compara e diz **Satélites gravados e conferidos**. O rádio reinicia sozinho no fim. A hora vem do GPS do rádio: sem relógio, ponha Settings › GPS em Always e espere o fix.

<label class="marca-check"><input type="checkbox" id="sat-ciente"> <span>Entendo que a gravação troca as passagens que já estão no rádio.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="sat-gravar" disabled>Gravar no rádio</button><button type="button" class="botao" id="sat-bin" disabled>Baixar o arquivo (.bin)</button><button type="button" class="botao" id="sat-wx" disabled>Baixar para o wx.py (.json e .tle)</button></div>
<p class="msg" id="sat-msg-gravar" aria-live="polite"></p>

## Pelo terminal {#terminal}

Continua valendo. **Baixar para o wx.py** salva o `satelites.json` e o `satelites.tle` com as suas escolhas; com os dois na mesma pasta:

```
python3 tools/wx.py --port PORTA sat satelites.json
python3 tools/wx.py --port PORTA sat satelites.json --days 7 --min-el 10
```

O `.bin` é a mesma imagem que vai para o rádio (formato SAXB, descrito em `docs/HARDWARE.md`), útil para conferir ou guardar.

## Como funciona {#como-funciona}

- A conta é a mesma do `wx.py`: SGP4 (o [satellite.js](https://github.com/shashwatak/satellite-js), licença MIT, copiado para o site, sem CDN), passo de 20 segundos, 9 pontos por passagem com direção, elevação e Doppler.
- Começa dez minutos antes de agora, como o `wx.py`. Se você calculou e demorou mais de meia hora para gravar, a página refaz a conta antes.
- A imagem tem até 16 satélites e 890 passagens e ocupa no máximo 32 KB. A gravação apaga só os 8 setores da área de satélites, escreve o cabeçalho por último (uma gravação cortada no meio não deixa lista quebrada) e lê tudo de volta.
- O teste `site/tests/sat.test.mjs` confere que esta página e o `wx.py sat --dry` geram os mesmos bytes, com os mesmos TLEs, posição e hora.
