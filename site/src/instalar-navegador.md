---
title: Instalar pelo navegador (beta)
description: Assistente passo a passo para fazer backup, gravar a Hacked Edition e personalizar o UV-32 pelo Chrome ou Edge, com o cabo. Nada sai do seu computador.
nav: instalar
head: <script type="module" src="js/instalar-uv32.js"></script>
banner: uv32
kicker: Assistente pelo navegador
---
# Instalar pelo navegador <span class="selo beta">beta</span>

Um assistente em cinco passos, tudo no seu navegador: os arquivos baixados e o backup ficam no seu computador, nada é enviado para lugar nenhum. Precisa do **Chrome ou Edge num computador** (Web Serial) e do cabo de programação de dois pinos (CH340).

> [!PERIGO]
> **No UV-32 não existe volta ao firmware de fábrica da Baofeng.** O rádio não entrega uma cópia do firmware original e não há arquivo de fábrica para regravar. Depois de gravar, o rádio fica no WaveX (dá para gravar qualquer versão do WaveX de novo). Se você pode querer o original de volta, **não grave**.

> [!AVISO]
> Só para o **Baofeng UV-32**. Esta página é **beta**: o protocolo foi conferido byte a byte contra a ferramenta `tools/wx.py`, mas esta página ainda não foi usada num rádio de verdade. A lista do que falta testar está no fim. O rádio só transmite em 144-148 e 430-440 MHz, e transmitir exige licença de radioamador.

<p id="sem-serial" class="msg ruim" hidden>Este navegador não tem Web Serial. Use o Chrome ou o Edge num computador (não funciona no celular nem no Firefox ou Safari).</p>

<div id="suporte" class="suporte" hidden></div>

<ul class="precisa" aria-label="Você vai precisar de">
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="8" width="14" height="14" rx="2"/><path d="M9 8V2M9 13h6M9 17h6"/></svg><span>Um <strong>UV-32</strong> (só esse modelo)</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v14M8 6l4-4 4 4M7 12v2a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-2"/><circle cx="12" cy="19" r="2.5"/></svg><span><strong>Cabo de dois pinos</strong> com CH340</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span><strong>Chrome ou Edge</strong> num computador</span></li>
<li><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg><span>Uns minutos, CHIRP fechado</span></li>
</ul>

<ol class="passos">
<li class="passo" id="passo-backup" data-estado="aberto">
<h2>Backup do rádio</h2>
<p>Se o rádio <strong>já está com WaveX 8.5 ou mais novo</strong> (qualquer edição), o backup copia o chip de memória inteiro (2 MB: canais, zonas, repetidoras, Studio, imagem de abertura). Leva alguns minutos.</p>
<ol>
<li>Feche o CHIRP e outros programas que usam a porta.</li>
<li>Ligue o rádio normalmente e deixe na tela inicial. Encaixe o cabo bem até o fim.</li>
<li>Clique em <strong>Fazer backup</strong> e escolha a porta <strong>USB-SERIAL CH340</strong>.</li>
</ol>
<p><button class="botao principal" id="b-backup" type="button">Fazer backup</button> <button class="botao" id="b-backup-parar" type="button" hidden>Parar</button></p>
<progress id="p-backup" max="1" value="0" hidden></progress>
<p id="m-backup" class="msg" aria-live="polite"></p>
<p>Depois de baixar, <strong>confira o arquivo</strong>: escolha aqui o backup que você salvou.</p>
<p><input type="file" id="f-confere" accept=".bin"></p>
<p id="m-confere" class="msg" aria-live="polite"></p>
<details>
<summary>Meu rádio ainda está com o firmware de fábrica</summary>
<p>O firmware de fábrica não responde ao backup: não há o que copiar. Os canais do firmware de fábrica não passam para o WaveX; anote ou exporte pelo CHIRP antes, se quiser.</p>
<label class="marca-check"><input type="checkbox" id="c-fabrica"> <span>Meu rádio está com o firmware de fábrica e eu entendo que ele <strong>não volta</strong> para esse firmware depois de gravar.</span></label>
</details>
</li>

<li class="passo" id="passo-instalar" data-estado="bloqueado">
<h2>Gravar a Hacked Edition</h2>
<fieldset id="fs-instalar" disabled>
<p><label for="s-versao">Versão</label><br><select id="s-versao"><option>carregando...</option></select></p>
<label class="marca-check"><input type="checkbox" id="c-escuta"> <span>Só recepção: o rádio nunca transmite (bom para quem ainda não tem licença).</span></label>
<label class="marca-check"><input type="checkbox" id="c-modelo"> <span>Meu rádio é um <strong>Baofeng UV-32</strong>.</span></label>
<label class="marca-check"><input type="checkbox" id="c-volta"> <span>Entendo que <strong>não existe volta</strong> ao firmware de fábrica e gravo por minha conta e risco.</span></label>
<ol>
<li>Cabo encaixado, rádio ligado.</li>
<li>Clique em <strong>Gravar</strong> e escolha a porta. A página coloca o rádio no modo de atualização sozinha: não precisa segurar tecla.</li>
<li>Se ela pedir, desligue o rádio, espere dois segundos e ligue de novo. Leva uns 15 segundos.</li>
<li>Quando o rádio mostrar uma frequência, tire o cabo para ouvir o alto-falante.</li>
</ol>
<p><button class="botao principal" id="b-gravar" type="button">Gravar</button> <button class="botao" id="b-gravar-parar" type="button" hidden>Cancelar</button></p>
<progress id="p-gravar" max="1" value="0" hidden></progress>
<p id="m-gravar" class="msg" aria-live="polite"></p>
</fieldset>
<details><summary>Registro</summary><pre id="log" class="log"></pre></details>
</li>

<li class="passo" id="passo-idioma" data-estado="aberto">
<h2 id="idioma">Idioma das telas</h2>
<p>A partir da hx2, as palavras em português e espanhol ficam num pacote à parte (<code>idiomas-hx.lng</code>, 13 KB) na memória do rádio, em 0x1F9000. <strong>Sem ele o rádio mostra inglês.</strong> Rádio ligado na tela inicial, cabo encaixado. Depois escolha em <kbd>OK</kbd> › Settings, página 9 (tecla <kbd>9</kbd>), linha Idioma.</p>
<label class="marca-check"><input type="checkbox" id="c-idioma" checked> <span>Mandar o idioma logo depois de gravar (recomendado).</span></label>
<p><button class="botao principal" id="b-idioma" type="button">Mandar o idioma para o rádio</button> <a id="a-idioma" class="pequeno" href="instalar.html#downloads" download hidden>Baixar o pacote de idiomas</a></p>
<progress id="p-idioma" max="1" value="0" hidden></progress>
<p id="m-idioma" class="msg" aria-live="polite"></p>
<p class="pequeno">Pelo terminal: <code>python3 tools/wx.py --port PORTA lang idiomas-hx.lng</code></p>
</li>

<li class="passo" id="passo-personalizar" data-estado="aberto">
<h2>Personalizar: seu indicativo e a abertura</h2>
<p>O firmware vem sem indicativo de ninguém. O que você escrever aqui vai só para o <strong>seu</strong> rádio, pelo cabo, e aparece na abertura e no painel da tela inicial. Rádio ligado na tela inicial, cabo encaixado.</p>
<p><label for="t-call">Indicativo (até 11 letras)</label><br><input type="text" id="t-call" maxlength="11" autocomplete="off" spellcheck="false" placeholder="PY2ABC"></p>
<p><label for="t-linha2">Segunda linha (até 23 letras)</label><br><input type="text" id="t-linha2" maxlength="23" autocomplete="off" spellcheck="false"></p>
<p><label for="f-imagem">Imagem de abertura (opcional; sem escolher, vai a da versão)</label><br><input type="file" id="f-imagem" accept="image/*"></p>
<canvas id="cv-imagem" width="240" height="320" class="tela" aria-label="Prévia da imagem de abertura"></canvas>
<label class="marca-check"><input type="checkbox" id="c-imagem" checked> <span>Mandar também a imagem de abertura (2 a 3 minutos).</span></label>
<p><button class="botao principal" id="b-personalizar" type="button">Mandar para o rádio</button></p>
<progress id="p-personalizar" max="1" value="0" hidden></progress>
<p id="m-personalizar" class="msg" aria-live="polite"></p>
<h3 id="voz">Voz em português (opcional)</h3>
<p>O rádio fala o canal, a frequência e os avisos em português com o pacote de voz da versão (<code>voz-ptbr.bin</code>, GPL-3.0, uns minutos pelo cabo). Rádio ligado na tela inicial, cabo encaixado. A voz vem desligada: depois de mandar, ligue em <kbd>OK</kbd> › Settings › Speak.</p>
<p><button class="botao" id="b-voz" type="button">Mandar a voz para o rádio</button> <a id="a-voz" class="pequeno" href="instalar.html#downloads" download hidden>Baixar o pacote de voz</a></p>
<progress id="p-voz" max="1" value="0" hidden></progress>
<p id="m-voz" class="msg" aria-live="polite"></p>
<p class="pequeno">Pelo terminal: <code>python3 tools/wx.py --port PORTA voice voz-ptbr.bin</code></p>
</li>

<li class="passo" id="passo-voltar" data-estado="aberto">
<h2>Voltar atrás</h2>
<p><strong>Para o firmware de fábrica: não existe.</strong> O que dá para fazer:</p>
<ul>
<li>Gravar de novo a Hacked Edition, outra versão dela, ou o <a href="ferramenta/index.html">WaveX original</a> (gravador do projeto WaveX, em inglês). O carregador do rádio nunca é apagado, então uma gravação interrompida pode ser repetida.</li>
<li>Guardar o backup do passo 1. Ele é a cópia completa do chip de memória e serve para recuperar canais e ajustes com as ferramentas do WaveX.</li>
</ul>
</li>
</ol>

## O que ainda precisa ser testado num rádio

Esta página foi conferida no computador contra o `tools/wx.py`, que já gravou e personalizou um UV-32. Falta confirmar, num rádio, pela página:

- o backup completo de 2 MB pelo link do WaveX 8.5+ e a velocidade;
- a gravação pelo carregador com o eco do cabo K-plug, em Windows, Mac e Linux;
- a gravação partindo do firmware de fábrica (primeira instalação) e partindo de outro WaveX;
- o Studio com indicativo e segunda linha, e a imagem de abertura escolhida pelo usuário;
- o tema Studio (`T 5`) depois de mandar o Studio;
- a opção só recepção.

Encontrou algo? Abra um [relato no GitHub](https://github.com/fernandofatech/wavex-uv32-hacked/issues) com o sistema, o navegador e o registro desta página.
