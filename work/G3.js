const U = 39.3700787, mm = v => +(v / U).toFixed(2);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const own = comps.map(c => ({ id: c.primitiveId, d: c.designator })).sort((a, b) => b.id.length - a.id.length);
const dc = pid => { for (const c of own) { if (pid.indexOf(c.id) === 0) return c.d; } return 'FREE'; };
const idx = {};
for (const p of await eda.pcb_PrimitivePad.getAll())
  idx[p.primitiveId] = 'PAD ' + dc(p.primitiveId) + '.' + p.padNumber + '[' + (p.net || '-') + ']@' + mm(p.x) + ',' + mm(p.y);
for (const l of await eda.pcb_PrimitiveLine.getAll())
  idx[l.primitiveId] = 'LINE ' + l.net + '/L' + l.layer + ' (' + mm(l.startX) + ',' + mm(l.startY) + '->' + mm(l.endX) + ',' + mm(l.endY) + ')';
for (const v of await eda.pcb_PrimitiveVia.getAll())
  idx[v.primitiveId] = 'VIA ' + v.net + '@' + mm(v.x) + ',' + mm(v.y);
for (const r of await eda.pcb_PrimitiveRegion.getAll()) idx[r.primitiveId] = 'REGION/L' + r.layer;
for (const p of await eda.pcb_PrimitivePour.getAll()) idx[p.primitiveId] = 'POUR ' + (p.net || '') + '/L' + p.layer;
const d = await eda.pcb_Drc.checkDetailed({});
const list = (d.violations || []).map(x => ({
  e: x.errorType, x: mm(x.position.x), y: mm(x.position.y),
  a: idx[x.obj1] || (x.obj1Type + '/' + x.obj1), b: idx[x.obj2] || (x.obj2Type + '/' + x.obj2),
  t1: x.obj1Type, t2: x.obj2Type
}));
const cnt = {}; for (const it of list) cnt[it.e] = (cnt[it.e] || 0) + 1;
return { total: d.totalCount, cnt, list };
