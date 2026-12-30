const M = 39.3700787, mm = v => (typeof v === 'number' ? +(v / M).toFixed(3) : v);
const pads = await eda.pcb_PrimitivePad.getAll();
const vias = await eda.pcb_PrimitiveVia.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const regions = await eda.pcb_PrimitiveRegion.getAll();
const pours = await eda.pcb_PrimitivePour.getAll();

const padsOf = pfx => pads.filter(p => (p.primitiveId || '').indexOf(pfx) === 0)
  .map(p => ({ id: p.primitiveId, n: String(p.padNumber), x: mm(p.x), y: mm(p.y), layer: p.layer, net: p.net || '' }))
  .sort((a, b) => a.id.localeCompare(b.id));

return ({
  comps: comps.filter(c => ['U3', 'J2', 'J3', 'C5'].includes(c.designator))
    .map(c => ({ d: c.designator, x: mm(c.x), y: mm(c.y), fp: c.footprintUuid || null, rot: c.rotation })),
  U3: padsOf('bf26f3e942faeb8d'),
  J2: padsOf('9c47f68f742fc4ba'),
  J3: padsOf('63066093df36e028'),
  vias: vias.map(v => ({ id: v.primitiveId, x: mm(v.x), y: mm(v.y), net: v.net, hole: mm(v.holeDia), dia: mm(v.outerDia) })),
  nLines: lines.length,
  lines: lines.map(l => ({ id: l.primitiveId, net: l.net, layer: l.layer,
    x1: mm(l.startX), y1: mm(l.startY), x2: mm(l.endX), y2: mm(l.endY) })),
  regions: regions.map(r => ({ id: r.primitiveId, layer: r.layer, net: r.net || '', raw: r.complexPolygon && r.complexPolygon.getSource ? r.complexPolygon.getSource() : null })),
  pours: pours.map(p => ({ id: p.primitiveId, net: p.net, layer: p.layer }))
});
