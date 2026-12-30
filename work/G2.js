const M = 39.3700787, log = [], err = [];
const ps = await eda.pcb_PrimitivePour.getAll();
for (const p of ps) {
  try { await eda.pcb_PrimitivePour.delete(p.primitiveId); log.push({ delPour: p.primitiveId }); }
  catch (e) { err.push({ del: p.primitiveId, e: String(e).slice(0, 80) }); }
}
await new Promise(r => setTimeout(r, 1200));
// 重新建同样的全板 GND 铺铜（底层）
try {
  const cp = await eda.pcb_MathPolygon.createComplexPolygon(['R', 12, 2744, 3913, 2732, 0, 0]);
  const r = await eda.pcb_PrimitivePour.create('GND', 2, cp);
  log.push({ newPour: (r && r.getState_PrimitiveId) ? r.getState_PrimitiveId() : 'ok' });
} catch (e) { err.push({ create: String(e).slice(0, 160) }); }
await new Promise(r => setTimeout(r, 1500));
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); } catch (e) { err.push({ rebuild: String(e).slice(0, 80) }); }
await new Promise(r => setTimeout(r, 14000));
try { await eda.pcb_Document.save(); log.push('saved'); } catch (e) { err.push({ save: String(e).slice(0, 80) }); }
await new Promise(r => setTimeout(r, 1200));
return { log, err };
