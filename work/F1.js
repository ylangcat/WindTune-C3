// ===== F1: 焊盘修复 + 补第3个耳机焊盘 =====
const M = 39.3700787, log = [], err = [];
const pads = await eda.pcb_PrimitivePad.getAll();

// 1) 修复所有被写成 [ELLIPSE, 孔mm, 真实直径mil] 的退化焊盘 -> 变成正圆
let fixed = 0;
for (const p of pads) {
  const s = p.pad;
  if (!s || s[0] !== 'ELLIPSE') continue;
  if (!(s[1] < s[2] * 0.5)) continue;
  try {
    await eda.pcb_PrimitivePad.modify(p.primitiveId, { pad: ['ELLIPSE', s[2], s[2]] });
    fixed++;
  } catch (e) { err.push({ op: 'pad', id: p.primitiveId, e: String(e).slice(0, 90) }); }
}
log.push({ fixedEllipsePads: fixed });

// 2) U3 八个焊盘统一 1.7mm 圆 + 补第 3 个耳机固定焊盘
const P8 = [
  ['bf26f3e942faeb8dpad1', 89.3801, 10.2794],
  ['bf26f3e942faeb8dpad2', 91.8793, 10.2794],
  ['bf26f3e942faeb8dpad3', 77.3809, 10.2794],
  ['bf26f3e942faeb8dpad4', 79.8801, 10.2794],
  ['bf26f3e942faeb8dpad5', 74.3809, 25.2806],
  ['bf26f3e942faeb8dpad6', 77.3809, 25.2806],
  ['bf26f3e942faeb8dpad7', 88.8801, 25.2806],
  ['bf26f3e942faeb8dpad8', 91.8793, 25.2806],
];
for (const [id, x, y] of P8) {
  try { await eda.pcb_PrimitivePad.modify(id, { x: x * M, y: y * M }); } catch (e) { err.push({ op: 'xy', id, e: String(e).slice(0, 60) }); }
  try { await eda.pcb_PrimitivePad.modify(id, { pad: ['ELLIPSE', 66.9, 66.9] }); } catch (e) { err.push({ op: 'pad8', id, e: String(e).slice(0, 60) }); }
}

// 3) 第 3 个耳机座焊盘（无网络，纯固定）。已有 pad3/pad4 = MONO，再补一个在 82.38
let p9 = null;
try {
  p9 = await eda.pcb_PrimitivePad.create(12, '9', 82.3801 * M, 10.2794 * M, 0,
    ['ELLIPSE', 66.9, 66.9], '', null, 0, 0, 0, false, 0);
  log.push({ pad9: p9 && p9.primitiveId ? p9.primitiveId : 'created' });
} catch (e) { err.push({ op: 'createPad9', e: String(e).slice(0, 160) }); }

await new Promise(r => setTimeout(r, 600));
return { log, err };
