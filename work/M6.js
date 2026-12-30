// 单位测试：把一条 GND 0.254mm 线改成 0.6mm，验证 lineWidth 单位
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll() || [];
const t = lines.find(l => l.net === 'GND' && Math.abs(l.lineWidth - 10) < 0.3);
if (!t) return { error: 'no candidate' };
const before = { id: t.primitiveId, w_mil: t.lineWidth, w_mm: +(t.lineWidth / M).toFixed(3) };
let err = null;
try {
  await eda.pcb_PrimitiveLine.modify(t.primitiveId, { lineWidth: 0.6 * M });
} catch (e) { err = String(e && e.message || e); }
const l2 = await eda.pcb_PrimitiveLine.getAll() || [];
const t2 = l2.find(l => l.primitiveId === t.primitiveId);
return { before, err, after: t2 ? { w_mil: t2.lineWidth, w_mm: +(t2.lineWidth / M).toFixed(3) } : null };
