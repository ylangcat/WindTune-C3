const M = 39.3700787, log = [], err = [];
// 1) 删掉原有 3 个似乎包住 SMA 外壳脚的禁止区
const regs = await eda.pcb_PrimitiveRegion.getAll();
for (const r of regs) {
  try { await eda.pcb_PrimitiveRegion.delete(r.primitiveId); log.push({ delRegion: r.primitiveId }); }
  catch (e) { err.push({ del: r.primitiveId, e: String(e).slice(0, 60) }); }
}
await new Promise(r => setTimeout(r, 400));

// 2) 只保留：SMA 中心信号脚 (94,45) 2.54mm 见方
const cp = await eda.pcb_MathPolygon.createComplexPolygon(['R', 92.7301 * M, 43.7301 * M, 2.54 * M, 2.54 * M, 0, 0]);
try {
  const r = await eda.pcb_PrimitiveRegion.create(12, cp, [6, 7], 'SMA_KEEPOUT_ANT', 10, false);
  log.push({ newRegion: (r && r.getState_PrimitiveId) ? r.getState_PrimitiveId() : 'ok' });
} catch (e) { err.push({ create: String(e).slice(0, 160) }); }

await new Promise(r => setTimeout(r, 500));
const after = await eda.pcb_PrimitiveRegion.getAll();
log.push({ regionCount: after.length, polys: after.map(z => z.complexPolygon && z.complexPolygon.getSource ? z.complexPolygon.getSource() : null) });
return { log, err };
