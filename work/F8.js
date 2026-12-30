const M = 39.3700787, X = v => v * M;
const log = [], err = [];
// 删掉上一步创建的 3 段 +3V3
for (const l of await eda.pcb_PrimitiveLine.getAll()) {
  if (l.net !== '+3V3') continue;
  const x1 = l.startX / M, y1 = l.startY / M, x2 = l.endX / M, y2 = l.endY / M;
  const a = Math.abs(x1 - 61.23) < 0.02 && Math.abs(y1 - 19.40) < 0.02 && Math.abs(x2 - 60.90) < 0.02 && Math.abs(y2 - 19.40) < 0.02;
  const b = Math.abs(x1 - 60.90) < 0.02 && Math.abs(y1 - 19.40) < 0.02 && Math.abs(x2 - 60.90) < 0.02 && Math.abs(y2 - 38.02) < 0.02;
  const c = Math.abs(x1 - 60.90) < 0.02 && Math.abs(y1 - 38.02) < 0.02 && Math.abs(x2 - 62.52) < 0.02 && Math.abs(y2 - 39.31) < 0.02;
  if (a || b || c) { try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push({ del: [x1, y1, x2, y2] }); } catch (e) { err.push('' + e); } }
}
await new Promise(r => setTimeout(r, 300));
const W = 0.508;
// 竖直段保持 x=61.23 到 y=30.60，再左拐让开喇叭焊盘，再下行接回 y=39.31 干线
const N = [
  [61.23, 19.40, 61.23, 30.60],
  [61.23, 30.60, 60.90, 30.60],
  [60.90, 30.60, 60.90, 38.02],
  [60.90, 38.02, 62.52, 39.31],
];
for (const [a, b, c, d] of N) {
  try { await eda.pcb_PrimitiveLine.create('+3V3', 1, X(a), X(b), X(c), X(d), X(W)); }
  catch (e) { err.push({ line: [a, b, c, d], e: String(e).slice(0, 70) }); }
}
log.push({ created: N.length });
await new Promise(r => setTimeout(r, 400));
return { log, err };
