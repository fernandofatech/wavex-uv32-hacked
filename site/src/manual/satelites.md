---
title: Satélites
description: Acompanhar satélites de radioamador no UV-32 Hacked Edition: lista de passagens, mapa do céu, azimute, elevação, Doppler e transmissão no uplink.
group: Recursos
order: 21
---
# Satélites

O app **Satellites** (grupo Sky & map) mostra as próximas passagens, quanto falta e a altura máxima.

<div class="telas">
<figure><img class="tela" src="../img/telas/satelites.png" alt="Lista de próximas passagens: ISS, SO-50, AO-91 e outros"><figcaption>Próximas passagens (ilustração)</figcaption></figure>
<figure><img class="tela" src="../img/telas/satelite_passagem.png" alt="Passagem da ISS com mapa do céu, azimute, elevação e Doppler"><figcaption>Seguindo uma passagem (ilustração)</figcaption></figure>
</div>

1. Escolha com <kbd>▲</kbd> <kbd>▼</kbd> e aperte <kbd>OK</kbd>. Pode entrar antes de o satélite nascer: o rádio fica esperando.
2. O **mapa do céu** <span class="selo ok">HX</span> mostra o caminho (norte para cima, horizonte e 45 graus): o ponto verde é onde ele nasce, o quadrado é onde ele está agora.
3. **Az** é para onde apontar a antena, **El** a altura. O **Doppler** é corrigido sozinho.
4. Num satélite FM com subida, o <kbd>PTT</kbd> transmite no uplink com o tom certo, sempre dentro das faixas de radioamador da região escolhida.
5. <kbd>Back</kbd> volta para a lista.

## Atualizar as passagens

As passagens são calculadas no computador para a sua posição e vão pelo cabo, para o chip de memória do rádio. O jeito mais fácil é a página **[Satélites no rádio](../satelites.html)**: localizador, latitude e longitude ou a localização do navegador, a lista de satélites com descida, subida, tom e modo, e um botão para gravar (Chrome ou Edge). A posição fica só no seu navegador.

Pelo terminal, com o `tools/wx.py` do repositório: `python3 tools/wx.py --port PORTA sat satelites.json`, onde o JSON lista os arquivos de TLE (`tle_files`), os satélites (`satellites`, com nome e NORAD) e o seu localizador (`locator`). `--days` diz quantos dias calcular (padrão 10). Sem passagens o app diz `No passes loaded`; com todas vencidas, `All past: get new ones`.

<span class="selo ok">HX</span> Cada satélite pode ter o seu modo de recepção (FM, NFM, AM, USB). O painel da tela inicial mostra a próxima passagem.
