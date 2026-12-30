const U = 39.3700787, mm = v => +(v / U).toFixed(2);
const log = [];
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); } catch (e) { log.push('rebuildErr:' + e); }
await new Promise(r => setTimeout(r, 13000));
try { await eda.pcb_Document.save(); log.push('saved'); } catch (e) { log.push('saveErr:' + e); }
await new Promise(r => setTimeout(r, 1500));
const d = await eda.pcb_Drc.checkDetailed({});
const idx = {};
for (const p of await eda.pcb_PrimitivePad.getAll()) idx[p.primitiveId] = 'PAD' + p.padNumber + '[' + (p.net || '-') + ']';
for (const l of await eda.pcb_PrimitiveLine.getAll()) idx[l.primitiveId] = 'LINE' + l.net + '/L' + l.layer + '(' + mm(l.startX) + ',' + mm(l.startY) + '-' + mm(l.endX) + ',' + mm(l.endY) + ')';
for (const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId] = 'VIA' + v.net + '(' + mm(v.x) + ',' + mm(v.y) + ')';
for (const r of await eda.pcb_PrimitiveRegion.getAll()) idx[r.primitiveId] = 'REGION/L' + r.layer;
for (const p of await eda.pcb_PrimitivePour.getAll()) idx[p.primitiveId] = 'POUR' + (p.net || '') + '/L' + p.layer;
const list = (d.violations || []).map(x => ({
  e: x.errorType, x: mm(x.position.x), y: mm(x.position.y),
  a: idx[x.obj1] || x.obj1Type, b: idx[x.obj2] || x.obj2Type
}));
const cnt = {};
for (const it of list) cnt[it.e] = (cnt[it.e] || 0) + 1;
return { log, total: d.totalCount, cnt, list };
