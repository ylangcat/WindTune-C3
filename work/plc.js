const M = 3.937007874;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = [];
for (const c of comps) {
  out.push({ id: c.primitiveId, des: c.designator, x: +(c.x/M).toFixed(2), y: +(c.y/M).toFixed(2), rot: c.rotation, layer: c.layer });
}
const lines = await eda.pcb_PrimitiveLine.getAll();
const ld = lines.map(l => ({ id: l.primitiveId, net: l.net, layer: l.layer,
  x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
  x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2), w: +(l.lineWidth/M).toFixed(3) }));
const vias = await eda.pcb_PrimitiveVia.getAll();
const vd = vias.map(v => ({ id: v.primitiveId, x: +(v.x/M).toFixed(2), y: +(v.y/M).toFixed(2), net: v.net }));
return { comps: out, nLines: ld.length, nVias: vd.length, vias: vd };
