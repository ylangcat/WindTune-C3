const M = 39.3700787, X = v => v * M;
const log = [], err = [];

// 1) 删掉 x=91.86 的 GND 竖直长 stitch（y 29.21 -> 42.06），给 SPK_R- 让路
for (const l of await eda.pcb_PrimitiveLine.getAll()) {
  if (l.net !== 'GND') continue;
  const x1 = l.startX / M, y1 = l.startY / M, x2 = l.endX / M, y2 = l.endY / M;
  const stitch = Math.abs(x1 - 91.86) < 0.05 && Math.abs(x2 - 91.86) < 0.05 && Math.min(y1, y2) < 30 && Math.max(y1, y2) > 41;
  if (stitch) { try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push({ delGndStitch: 1 }); } catch (e) { err.push('' + e); } }
  // 顺便清掉 SPK_R- 旧走廊残留不需要动
}

// 2) C5.2 地 -> 短过孔接底层 GND 铺铜（原来是长 stitch，现在改为过孔）
try {
  await eda.pcb_PrimitiveVia.create('GND', X(92.70), X(29.21), X(0.3), X(0.6));
  log.push({ viaC5gnd: '92.70,29.21' });
} catch (e) { err.push({ via: String(e).slice(0, 100) }); }

// 3) SPK_R- 走廊外移到 x=94.20
for (const l of await eda.pcb_PrimitiveLine.getAll()) {
  if (l.net !== 'SPK_R-') continue;
  const x1 = l.startX / M, y1 = l.startY / M, x2 = l.endX / M, y2 = l.endY / M;
  const near = Math.abs(x1 - 93.6) < 0.05 || Math.abs(x2 - 93.6) < 0.05;
  if (near) { try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push({ delRminus: [x1, y1, x2, y2] }); } catch (e) { err.push('' + e); } }
}
await new Promise(r => setTimeout(r, 300));
const W = 0.508;
const NEWR = [
  [91.879, 25.281, 94.200, 25.281],
  [94.200, 25.281, 94.200, 32.000],
  [94.200, 32.000, 69.789, 32.000],
  [69.789, 32.000, 69.789, 34.000],
];
for (const [a, b, c, d] of NEWR) {
  try { await eda.pcb_PrimitiveLine.create('SPK_R-', 1, X(a), X(b), X(c), X(d), X(W)); }
  catch (e) { err.push({ line: [a, b, c, d], e: String(e).slice(0, 70) }); }
}
log.push({ reroutedRminus: NEWR.length });
await new Promise(r => setTimeout(r, 500));
return { log, err };
