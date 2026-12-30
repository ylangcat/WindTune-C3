const M = 39.3700787, log = [], err = [];
const id = '198734b49709bdf5';
let ps = await eda.pcb_PrimitivePad.getAll();
let p = ps.find(x => x.primitiveId === id);
if (!p) { err.push('not found, try by padNumber9'); p = ps.find(x => String(x.padNumber) === '9' && !(x.net || '')); }
if (!p) {
  // 重建：先建在空白处，再改坐标
  try {
    const np = await eda.pcb_PrimitivePad.create(1, '9', 20 * M, 20 * M, 0, ['ELLIPSE', 66.9, 66.9], '', null, 0, 0, 0, false, 0);
    log.push({ recreated: (np && np.getState_PrimitiveId) ? np.getState_PrimitiveId() : 'ok' });
  } catch (e) { err.push({ create: String(e).slice(0, 160) }); }
  ps = await eda.pcb_PrimitivePad.getAll();
  p = ps.find(x => String(x.padNumber) === '9' && !(x.net || ''));
}
if (p) {
  try { await eda.pcb_PrimitivePad.modify(p.primitiveId, { x: 82.3801 * M, y: 10.2794 * M }); } catch (e) { err.push({ xy: String(e).slice(0, 100) }); }
  await new Promise(r => setTimeout(r, 500));
  const q = (await eda.pcb_PrimitivePad.getAll()).find(x => x.primitiveId === p.primitiveId);
  log.push({ id: p.primitiveId, now: q ? { x: +(q.x / M).toFixed(3), y: +(q.y / M).toFixed(3), pad: q.pad, L: q.layer } : null });
}
await new Promise(r => setTimeout(r, 400));
return { log, err };
