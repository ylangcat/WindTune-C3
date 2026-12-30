const M = 39.3700787, log = [], err = [];
// U3.1(+5V) 需要一颗换层过孔把 L2 走线接到多层焊盘上（之前误删，导致 +5V 断岛）
const vias = await eda.pcb_PrimitiveVia.getAll();
const has = vias.some(v => Math.abs(v.x / M - 89.38) < 0.15 && Math.abs(v.y / M - 10.28) < 0.15 && v.net === '+5V');
if (!has) {
  try { await eda.pcb_PrimitiveVia.create('+5V', 89.3801 * M, 10.2794 * M, 0.3 * M, 0.6 * M); log.push('via+5V@U3.1'); }
  catch (e) { err.push({ via: String(e).slice(0, 120) }); }
} else log.push('already');
await new Promise(r => setTimeout(r, 800));
try { await eda.pcb_PrimitivePour.rebuildCopperRegionsByLayer(2); log.push('rebuildL2'); } catch (e) { err.push({ rb: String(e).slice(0, 80) }); }
await new Promise(r => setTimeout(r, 12000));
try { await eda.pcb_Document.save(); log.push('saved'); } catch (e) { err.push({ save: String(e).slice(0, 60) }); }
await new Promise(r => setTimeout(r, 1000));
const d = await eda.pcb_Drc.checkDetailed({});
const cnt = {}; for (const x of (d.violations || [])) cnt[x.errorType] = (cnt[x.errorType] || 0) + 1;
return { log, err, total: d.totalCount, cnt };
