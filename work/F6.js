const M = 39.3700787, X = v => v * M;
const log = [], err = [];
const SPK = ['SPK_L+', 'SPK_L-', 'SPK_R+', 'SPK_R-'];

// ---------- 1) 删掉所有旧的/悬空的喇叭走线 ----------
const lines0 = await eda.pcb_PrimitiveLine.getAll();
let delLine = 0;
for (const l of lines0) {
  if (!SPK.includes(l.net)) continue;
  try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); delLine++; }
  catch (e) { err.push({ delLine: l.primitiveId, e: String(e).slice(0, 60) }); }
}
log.push({ delLine });

// ---------- 2) 删掉位置错误的过孔 ----------
const vias0 = await eda.pcb_PrimitiveVia.getAll();
const killVia = [];
for (const v of vias0) {
  const x = v.x / M, y = v.y / M;
  const isLplus = v.net === 'SPK_L+' && Math.abs(x - 62.29) < 0.2 && Math.abs(y - 33.5) < 0.2;
  const isGndStitch = v.net === 'GND' && Math.abs(x - 92.7) < 0.2 && Math.abs(y - 29.21) < 0.2;
  const isPadVia = v.net === '+5V' && Math.abs(x - 89.38) < 0.1 && Math.abs(y - 10.279) < 0.1;
  if (isLplus || isGndStitch || isPadVia) killVia.push(v);
}
for (const v of killVia) {
  try { await eda.pcb_PrimitiveVia.delete(v.primitiveId); log.push({ delVia: v.net + '@' + (v.x / M).toFixed(2) + ',' + (v.y / M).toFixed(2) }); }
  catch (e) { err.push({ delVia: v.primitiveId, e: String(e).slice(0, 60) }); }
}

// ---------- 3) +3V3 竖直段让位 x=61.23 -> 60.90 ----------
for (const l of await eda.pcb_PrimitiveLine.getAll()) {
  if (l.net !== '+3V3') continue;
  const x1 = l.startX / M, y1 = l.startY / M, x2 = l.endX / M, y2 = l.endY / M;
  const vert = Math.abs(x1 - 61.23) < 0.05 && Math.abs(x2 - 61.23) < 0.05 && Math.min(y1, y2) < 20 && Math.max(y1, y2) > 37;
  const diag = Math.abs(x1 - 61.23) < 0.05 && Math.abs(y1 - 38.02) < 0.05 && Math.abs(x2 - 62.52) < 0.05 && Math.abs(y2 - 39.31) < 0.05;
  if (vert || diag) { try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push({ del3V3: diag ? 'diag' : 'vert' }); } catch (e) { err.push({ del3V3: 1, e: '' + e }); } }
}
const W3 = 0.508;
const NEW3 = [
  [61.23, 19.40, 60.90, 19.40],
  [60.90, 19.40, 60.90, 38.02],
  [60.90, 38.02, 62.52, 39.31],
];
for (const [a, b, c, d] of NEW3) {
  try { await eda.pcb_PrimitiveLine.create('+3V3', 1, X(a), X(b), X(c), X(d), X(W3)); }
  catch (e) { err.push({ new3V3: [a, b, c, d], e: String(e).slice(0, 70) }); }
}

// ---------- 4) 四个喇叭焊盘（顶层贴片，1.7mm 圆） ----------
const PAD4 = [
  ['1', 'SPK_L+', 62.291],
  ['2', 'SPK_L-', 64.790],
  ['3', 'SPK_R+', 67.290],
  ['4', 'SPK_R-', 69.789],
];
const Y_PAD = 34.000;
const madePads = [];
for (const [n, net, x] of PAD4) {
  try {
    const p = await eda.pcb_PrimitivePad.create(1, n, X(x), X(Y_PAD), 0, ['ELLIPSE', 66.9, 66.9], net, null, 0, 0, 0, false, 0);
    madePads.push({ n, net, x, id: (p && p.getState_PrimitiveId) ? p.getState_PrimitiveId() : 'ok' });
  } catch (e) { err.push({ pad: n, e: String(e).slice(0, 120) }); }
}
log.push({ madePads });

// ---------- 5) 重排四根喇叭线 ----------
const W = 0.508;
const ROUTE = [
  // SPK_L- : 顶层，经 y=30.0 走廊下到 64.79
  ['SPK_L-', 1, 74.381, 25.281, 74.381, 30.000],
  ['SPK_L-', 1, 74.381, 30.000, 64.790, 30.000],
  ['SPK_L-', 1, 64.790, 30.000, 64.790, 34.000],
  // SPK_R+ : 顶层，经 y=31.0 走廊下到 67.29
  ['SPK_R+', 1, 88.880, 25.281, 88.880, 31.000],
  ['SPK_R+', 1, 88.880, 31.000, 67.290, 31.000],
  ['SPK_R+', 1, 67.290, 31.000, 67.290, 34.000],
  // SPK_R- : 顶层，绕右侧 x=93.6 走廊，经 y=32.0 下到 69.79
  ['SPK_R-', 1, 91.879, 25.281, 93.600, 25.281],
  ['SPK_R-', 1, 93.600, 25.281, 93.600, 32.000],
  ['SPK_R-', 1, 93.600, 32.000, 69.789, 32.000],
  ['SPK_R-', 1, 69.789, 32.000, 69.789, 34.000],
  // SPK_L+ : 底层走廊（U3 焊盘是多层焊盘，可直接从焊盘起底层），一次换层回顶层
  ['SPK_L+', 2, 77.381, 25.281, 77.381, 29.000],
  ['SPK_L+', 2, 77.381, 29.000, 62.291, 29.000],
  ['SPK_L+', 2, 62.291, 29.000, 62.291, 31.500],
  ['SPK_L+', 1, 62.291, 31.500, 62.291, 34.000],
];
let nLine = 0;
for (const [net, lay, a, b, c, d] of ROUTE) {
  try { await eda.pcb_PrimitiveLine.create(net, lay, X(a), X(b), X(c), X(d), X(W)); nLine++; }
  catch (e) { err.push({ line: [net, lay, a, b, c, d], e: String(e).slice(0, 70) }); }
}
log.push({ nLine });

// ---------- 6) 一个换层过孔（SPK_L+ 交叉必需） ----------
try {
  await eda.pcb_PrimitiveVia.create('SPK_L+', X(62.291), X(31.500), X(0.3), X(0.6));
  log.push({ viaLplus: '62.291,31.500' });
} catch (e) { err.push({ via: String(e).slice(0, 100) }); }

await new Promise(r => setTimeout(r, 800));
return { log, err };
