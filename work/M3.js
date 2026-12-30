// 左下角三个输入孔 + MONO 网络 + R9/R10 阻值 + GND 连接
const M = 39.3700787;
const pads  = await eda.pcb_PrimitivePad.getAll() || [];
const comps = await eda.pcb_PrimitiveComponent.getAll() || [];
const lines = await eda.pcb_PrimitiveLine.getAll() || [];
const vias  = await eda.pcb_PrimitiveVia.getAll() || [];

const owner = (p) => {
  const pid = p.primitiveId || '';
  for (const c of comps) { if (pid.indexOf(c.primitiveId||'') === 0) return c.designator||''; }
  return '';
};

// 左下角三孔：x 73..82, y 8..12
const trio = pads.filter(p => p.x/M > 73 && p.x/M < 82 && p.y/M > 8 && p.y/M < 12)
  .map(p => ({ owner: owner(p), n: p.padNumber, net: p.net,
    x: +(p.x/M).toFixed(3), y: +(p.y/M).toFixed(3), L: p.layer,
    pad: p.pad, hole: p.hole, pid: p.primitiveId }))
  .sort((a,b) => a.x - b.x);

// MONO 全部对象
const monoPads = pads.filter(p => p.net === 'MONO').map(p => ({
  owner: owner(p), n: p.padNumber, x: +(p.x/M).toFixed(2), y: +(p.y/M).toFixed(2), L: p.layer,
  pad: p.pad, hole: p.hole }));
const monoLines = lines.filter(l => l.net === 'MONO').map(l => ({
  L: l.layer, w: +(l.lineWidth/M).toFixed(3),
  x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
  x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2) }));
const monoVias = vias.filter(v => v.net === 'MONO').map(v => ({ x: +(v.x/M).toFixed(2), y: +(v.y/M).toFixed(2) }));

// R9 / R10 参数
const rr = comps.filter(c => ['R9','R10'].includes(c.designator)).map(c => ({
  d: c.designator, mfr: c.manufacturer, mfrId: c.manufacturerId, lcsc: c.supplierId,
  x: +(c.x/M).toFixed(2), y: +(c.y/M).toFixed(2), rot: c.rotation }));

// 三孔附近的 GND 走线（判断中间孔怎么接地）
const gndNear = lines.filter(l => l.net === 'GND' &&
  Math.abs(l.startY/M - 10.28) < 2.5 && Math.abs(l.endY/M - 10.28) < 2.5 &&
  l.startX/M > 72 && l.endX/M > 72 && l.startX/M < 84 && l.endX/M < 84
).map(l => ({ L: l.layer, w: +(l.lineWidth/M).toFixed(2),
  x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
  x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2) }));

const gndViasNear = vias.filter(v => v.net === 'GND' && v.x/M > 72 && v.x/M < 86 && v.y/M > 6 && v.y/M < 16)
  .map(v => ({ x: +(v.x/M).toFixed(2), y: +(v.y/M).toFixed(2) }));

return { trio, monoPads, monoLines, monoVias, rr, gndNear, gndViasNear };
