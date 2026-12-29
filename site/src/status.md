---
title: Status dos testes
description: O que foi testado num UV-32 de verdade na Hacked Edition, o que ainda está em beta e o estado do CI.
nav: versoes
banner: duo
kicker: Transparência
---
# Status dos testes

O que cada versão já passou. "Num rádio" quer dizer um UV-32 gravado pelo cabo com o `tools/wx.py`.

| Versão | Base | Como foi testado |
| --- | --- | --- |
| hx4 (hx-9.2.2) | WaveX 9.0 | <span class="selo ok">sim, num rádio</span> |
| hx3 (hx-9.2.1) | WaveX 9.0 | <span class="selo ok">sim, num rádio</span> |
| hx2 (hx-9.1.1) | WaveX 9.0 | <span class="selo ok">sim, num rádio</span> |
| hx1 (hx-9.0.1) | WaveX 9.0 | <span class="selo ok">sim, num rádio</span> |

## Ferramentas do site {#ferramentas}

| Ferramenta | Estado |
| --- | --- |
| Assistente pelo navegador (backup, instalar, voz, Studio) | <span class="selo ok">testado num rádio</span> |
| Editor de canais: ler, editar, exportar | testado no computador (testes em Node contra o `wx.py`) |
| Editor de canais: gravar no rádio | <span class="selo ok">testado num rádio</span> (o mesmo caminho do `wx.py channels`) |
| Satélites: calcular e gravar no rádio | <span class="selo ok">testado num rádio</span> (a imagem da página, gravada com a mesma rotina, lida de volta idêntica) |

## CI {#ci}

Cada envio para o ramo `hacked` compila o firmware e publica o site. Os selos abaixo vêm direto do GitHub Actions.

<div class="selos-ci"><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml/badge.svg?branch=hacked" alt="Build" width="120" height="20" loading="lazy"></a><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml/badge.svg?branch=hacked" alt="Pages" width="120" height="20" loading="lazy"></a></div>

Achou um problema? Abra uma [issue](https://github.com/fernandofatech/wavex-uv32-hacked/issues) com a versão que aparece em Settings.
