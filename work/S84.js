const log = [], err = [];
const ps = await eda.pcb_PrimitivePour.getAll();
for (const p of ps) {
  try { await eda.pcb_PrimitivePour.delete(p.primitiveId); log.push({ delPour: p.primitiveId, L: p.layer }); }
  catch (e) { err.push({ del: p.primitiveId, e: String(e).slice(0, 80) }); }
}
await new Promise(r => setTimeout(r, 1200));
for (const lay of [2, 1]) {
  try {
    const cp = await eda.pcb_MathPolygon.createComplexPolygon(['R', 12, 2744, 3913, 2732, 0, 0]);
    const r = await eda.pcb_PrimitivePour.create('GND', lay, cp);
    log.push({ newPour: (r && r.getState_PrimitiveId) ? r.getState_PrimitiveId() : 'ok', lay });
  } catch (e) { err.push({ create: lay, e: String(e).slice(0, 160) }); }
  await new Promise(r => setTimeout(r, 800));
}
await new Promise(r => setTimeout(r, 1500));
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); } catch (e) { err.push({ rebuild: String(e).slice(0, 80) }); }
await new Promise(r => setTimeout(r, 18000));
try { await eda.pcb_Document.save(); log.push('saved'); } catch (e) { err.push({ save: String(e).slice(0, 80) }); }
await new Promise(r => setTimeout(r, 1500));
const now = await eda.pcb_PrimitivePour.getAll();
return { log, err, pours: now.map(p => ({ net: p.net, L: p.layer, id: p.primitiveId })) };
