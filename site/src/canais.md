---
title: Editor de canais
description: Abra o backup do assistente do UV-32, edite os canais numa tabela, importe e exporte CSV do CHIRP e grave de volta pelo cabo.
nav: ferramentas
head: <script type="module" src="js/editor-canais-uv32.js"></script>
banner: duo
kicker: Canais no navegador
wide: true
---
# Editor de canais <span class="selo beta">beta</span>

Abra o backup que o [assistente pelo navegador](instalar-navegador.html) salvou (o arquivo `.bin` de 2 MB), ou leia a lista do rádio pelo cabo, ou comece de um CSV do CHIRP. Edite na tabela e grave de volta: a lista inteira vai para a área de canais (0x1F0000) do jeito que o `tools/wx.py channels` grava, e é lida de volta e conferida.

> [!AVISO]
> **Beta.** A gravação usa o mesmo código do assistente, que ainda não foi testado num rádio. Antes de gravar, tenha um backup recente. Ler, editar e exportar não mexem no rádio.

> [!NOTA]
> Transmissão só em **144-148** e **430-440 MHz**. Um canal que transmitiria fora disso vira **só recepção**, com um aviso na linha. O firmware faz a mesma trava no rádio. O editor confere pela tabela do Brasil; no rádio vale a região escolhida em Settings › Região.

<div id="ed-sem-serial" class="aviso nota" hidden><p>Este navegador não fala com o cabo: dá para abrir, editar e exportar, mas para ler ou gravar use o Chrome ou o Edge num computador.</p></div>

<div class="ed-barra"><label class="botao principal">Abrir backup ou CSV<input type="file" id="ed-abrir" accept=".bin,.csv,text/csv"></label><button type="button" class="botao" id="ed-ler">Ler o rádio</button><button type="button" class="botao" id="ed-novo">Canal novo</button><button type="button" class="botao" id="ed-csv" disabled>Exportar CSV do CHIRP</button></div>
<p class="msg" id="ed-msg" aria-live="polite"></p>
<div class="ed-resumo" id="ed-resumo"></div>
<div class="tabela ed-tabela"><table><thead><tr><th>#</th><th>Nome</th><th>RX (MHz)</th><th>Desvio</th><th>Desvio ou TX</th><th>Tom</th><th>Modo</th><th>Potência</th><th>Varre</th><th>Zona</th><th>Aviso</th><th></th></tr></thead><tbody id="ed-linhas"></tbody></table></div>
<label class="marca-check"><input type="checkbox" id="ed-ok"> <span>Tenho um backup recente deste rádio e entendo que a gravação pelo navegador ainda não foi testada num rádio.</span></label>
<div class="ed-barra"><button type="button" class="botao principal" id="ed-gravar" disabled>Gravar no rádio</button></div>

## Como funciona {#como-funciona}

- O backup `.bin` do assistente é a memória inteira do rádio (2 MB); o editor lê só a lista de canais (0x1F0000) e os nomes das zonas (0x1F8000).
- Gravar substitui a lista inteira, até 1000 canais, como o `wx.py channels`. Antes, o editor confere que a área tem uma lista de canais ou está vazia; se tiver outra coisa, não grava.
- A lista é lida de volta e comparada byte a byte. Reinicie o rádio para ele ler a lista nova.
- O tom, o desvio e a zona de cada canal são guardados do jeito do WaveX; o editor não mexe em canal que você não mudou.

## Formatos {#formatos}

| Arquivo | Abre | Salva |
| --- | --- | --- |
| Backup do assistente (`.bin`, 2 MB) | sim | não: o backup continua sendo o original |
| CSV do CHIRP (o mesmo do `wx.py channels`) | sim (acrescenta) | sim |
| Lista de [repetidoras](repetidoras.html) | sim (pelo botão da página) | |
