// 查 C5 容值 + +5V 到 U3 pad1 的走线路径 + C5 周边
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll() || [];
const lines = await eda.pcb_PrimitiveLine.getAll() || [];
const vias  = await eda.pcb_PrimitiveVia.getAll() || [];
const pads  = await eda.pcb_PrimitivePad.getAll() || [];

let c5raw = comps.filter(c => (c.designator||'') === 'C5')[0] || {};
// 尝试多种字段取参数
let attrs = {};
for (const k of Object.keys(c5raw)) {
  const v = c5raw[k];
  if (v === null || v === undefined) continue;
  if (typeof v !== 'object') attrs[k] = v;
}

// +5V 走线（该区域）
const p5 = lines.filter(l => l.net === '+5V').map(l => ({
  L: l.layer, w: +(l.lineWidth/M).toFixed(3),
  x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
  x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2)
}));
const p5vias = vias.filter(v => v.net === '+5V').map(v => ({ x: +(v.x/M).toFixed(2), y: +(v.y/M).toFixed(2), hole: v.holeDiameter, dia: v.diameter }));

// C5 周边 6mm 内的器件
const c5x = (c5raw.x||0)/M, c5y = (c5raw.y||0)/M;
const nearComps = comps.filter(c => {
  const dx = (c.x||0)/M - c5x, dy = (c.y||0)/M - c5y;
  return Math.hypot(dx, dy) < 7 && (c.designator||'') !== 'C5';
}).map(c => ({ d: c.designator, x: +(c.x/M).toFixed(2), y: +(c.y/M).toFixed(2) }));

// C5 周边 6mm 内的焊盘（看它在给谁去耦）
const nearPads = pads.filter(p => Math.hypot(p.x/M - c5x, p.y/M - c5y) < 7).map(p => {
  const pid = p.primitiveId || '';
  let owner = '';
  for (const c of comps) { if (pid.indexOf(c.primitiveId||'') === 0) { owner = c.designator||''; break; } }
  return owner + '.' + p.padNumber + ' ' + p.net + ' @(' + (p.x/M).toFixed(2) + ',' + (p.y/M).toFixed(2) + ')';
});

return { attrs, p5, p5vias, nearComps, nearPads };
