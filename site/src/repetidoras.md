---
title: Repetidoras do Brasil
description: Repetidoras de radioamador do Brasil em 2 m e 70 cm, dos dados abertos da Anatel, por estado e faixa, em CSV do CHIRP para o editor de canais.
nav: ferramentas
head: <script type="module" src="js/repetidoras.js"></script>
banner: duo
kicker: Dados abertos
wide: true
---
# Repetidoras do Brasil

As repetidoras de radioamador licenciadas no Brasil, em **2 m** e **70 cm**, tiradas da lista pública de estações da Anatel. Filtre por estado, faixa ou cidade, baixe o CSV do CHIRP ou mande direto para o [editor de canais](canais.html).

> [!AVISO]
> A Anatel publica a frequência de cada estação, mas **não publica o tom (CTCSS)**, e a lista diz só as duas frequências da repetidora, não qual é a de saída. Aqui a de saída é a que fica na faixa usual de saída (146,6-147,4 MHz em 2 m; a mais alta em 70 cm). **Confira com o clube ou a LABRE** antes de transmitir, e acrescente o tom no editor.

<div class="filtros"><label>Estado <select id="r-uf"><option value="">Todos</option></select></label><label>Faixa <select id="r-faixa"><option value="">2 m e 70 cm</option><option value="2m">2 m</option><option value="70cm">70 cm</option></select></label><input type="search" id="r-busca" placeholder="Cidade ou indicativo" aria-label="Cidade ou indicativo"></div>
<div class="ed-barra"><button type="button" class="botao principal" id="r-editor" disabled>Abrir no editor de canais</button><button type="button" class="botao" id="r-csv" disabled>Baixar CSV do filtro</button></div>
<p class="msg" id="r-conta" aria-live="polite"></p>
<div class="tabela ed-tabela"><table><thead><tr><th>UF</th><th>Cidade</th><th>Saída (MHz)</th><th>Desvio</th><th>Faixa</th><th>Indicativo</th></tr></thead><tbody id="r-linhas"></tbody></table></div>

Tudo de uma vez: [repetidoras-br.csv](dados/repetidoras-br.csv) (CHIRP) e [repetidoras-br.json](dados/repetidoras-br.json).

## De onde vêm os dados {#fonte}

Fonte: **Anatel**, conjunto "Estações Licenciadas" do portal de dados abertos (dados.gov.br), arquivo de estações do serviço de radioamador, data da extração: <span id="r-data">ver o arquivo</span>. O portal lista o conjunto como dado aberto com atribuição; a página da licença não abriu para conferência automática, por isso a fonte vai citada aqui e no CSV.

Sem dados pessoais: o indicativo só aparece quando a repetidora é de um clube ou associação (pessoa jurídica). Sem nomes, endereços ou coordenadas.

O arquivo é gerado por `site/tools/repetidoras.py` a partir do CSV da Anatel; rode de novo para atualizar.

### Por que não outras listas {#outras-listas}

Diretórios como o RepeaterBook têm termos de uso que não permitem copiar a lista, e as listas de clubes e da LABRE não dizem se podem ser redistribuídas. O OpenStreetMap quase não tem repetidoras do Brasil. Por isso aqui só entra o que a Anatel publica como dado aberto.
