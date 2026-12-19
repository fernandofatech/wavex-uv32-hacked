// Editor de canais do UV-32: a tabela (canais-ui.js) com o adaptador do UV-32 (canais-uv32.js) e o link do WaveX
// (wx-serial.js). Gravar faz o que tools/wx.py channels faz: confere que a área de canais tem uma lista (ou está
// vazia), grava a lista nova (cabeçalho por último) e lê de volta para comparar. Só a área de canais (0x1F0000).
import { WaveX } from './wx-serial.js';
import { editor, T } from './canais-ui.js';
import * as uv from './canais-uv32.js';

const ERROS = (window.HX_T && window.HX_T._erros || []).map(([re, por]) => [new RegExp(re, 'g'), por]);
const traduz = t => ERROS.reduce((s, [re, por]) => s.replace(re, por), String(t));
let zonas = [];

async function comRadio(tarefa) {
  if (!('serial' in navigator)) throw new Error(T('ed.no_serial'));
  const porta = await navigator.serial.requestPort();
  const wx = await new WaveX(porta).open();
  try { return await tarefa(wx); } finally { await wx.close(); }
}

editor({
  file: 'uv32',
  limits: uv.limits,
  modes: ['FM', 'NFM', 'AM', 'USB'],
  powers: ['', 'High', 'Mid', 'Low'],
  zones: true,
  zoneCell: r => `<select data-c="zone" aria-label="${T('ed.c_zone')}">${Array.from({ length: 16 }, (_, z) =>
    `<option value="${z}"${String(z) === String(r.zone || 0) ? ' selected' : ''}>${z ? z + (zonas[z - 1] ? ' ' + zonas[z - 1].replace(/[&<>"]/g, '') : '') : '-'}</option>`).join('')}</select>`,
  setZone: (r, v) => { r.zone = v; },
  traduz,
  open(bytes) {
    const o = uv.open(bytes);
    zonas = o.zonas;
    return o;
  },
  saveBackup: null,
  writeNoBase: true,
  async read(diz) {
    return comRadio(async wx => {
      diz(T('ed.reading'));
      const area = await wx.read(uv.CHX, 16 + uv.CHX_MAX * uv.REC);
      const z = await wx.read(uv.ZON, 4 + 15 * 12);
      zonas = uv.decodeZones(z);
      const lista = uv.decodeChx(area) || [];
      return { rows: lista.map((c, i) => uv.toRow(c, i, zonas)), base: { zonas } };
    });
  },
  async write(rows, base, diz) {
    const img = uv.image(rows);
    return comRadio(async wx => {
      const head = await wx.read(uv.CHX, 16);
      const tem = String.fromCharCode(...head.subarray(0, 4));
      if (tem !== 'CHXB' && !head.subarray(0, 4).every(b => b === 0xFF)) throw new Error(T('ed.uv_other'));
      if (!confirm(T('ed.uv_confirm', rows.length))) return T('ed.cancelled');
      diz(T('ed.writing', rows.length));
      await wx.writeBlock(uv.CHX, img, (a, n) => diz(T('ed.progress', Math.round(100 * a / n))));
      const back = await wx.read(uv.CHX, img.length);
      if (!back.every((b, i) => b === img[i])) throw new Error(T('ed.differs'));
      return T('ed.uv_written', rows.length);
    });
  },
});
