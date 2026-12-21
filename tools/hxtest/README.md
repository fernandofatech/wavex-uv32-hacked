# Testes pelo cabo (Hacked Edition)

O firmware aceita, pelo cabo de programação, linhas `!K<n>=X` (tecla), `!H<n>=X` (app ou ação de tecla segurada),
`!R<n>=X` / `!L<n>=X` (botão). `X` = `'A' + soma dos bytes do comando % 26`. Responde `#ok s=<tela> m=<modo> i=<linha> d=<dual><voz><varredura>`
ou `#bad`. A linha `#st` traz `s=` (tela), `lp=` (volta mais lenta do laço, em meios-ms) e `sp=` (alto-falante, FM watch).

    PORT=/dev/cu.usbserial-110 python3 suite.py    # abre e fecha todos os apps
    PORT=/dev/cu.usbserial-110 python3 suite2.py   # VFO, canais, zonas, varredura, dual, FM

Cuidado: BACK durante a varredura de canais marca o canal como pulado (Configurações > Skips limpa). OK na varredura só abre os apps e ela continua; para parar, qualquer outra tecla (o suite2 usa a de FM duas vezes).
Nenhum comando transmite; os roteiros param se algum status mostrar `tx=1`.
