// "Qual é o meu rádio?": a ajuda para decidir. As respostas já estão na página, no idioma dela
// (#decide-respostas, uma por combinação, "*" para o resto); aqui só se escolhe qual mostrar.
const f = document.getElementById('decide');
if (f) {
  const out = document.getElementById('decide-r');
  const resp = [...document.querySelectorAll('#decide-respostas [data-r]')];
  f.addEventListener('change', () => {
    const nomes = [...new Set([...f.querySelectorAll('input[type=radio]')].map(i => i.name))];
    const vals = nomes.map(n => (f.querySelector(`input[name="${n}"]:checked`) || {}).value);
    if (vals.some(v => !v)) {
      // o primeiro já decide quando é "não": não precisa do segundo
      if (!vals[0] || ['nrfb', 'nrf', 'sim'].includes(vals[0])) { out.innerHTML = ''; return; }
    }
    const k = vals.join('|');
    const r = resp.find(e => e.dataset.r === k) || resp.find(e => e.dataset.r === '*');
    out.innerHTML = r ? r.innerHTML : '';
  });
}
