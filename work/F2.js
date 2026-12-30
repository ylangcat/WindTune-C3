const M = 39.3700787, log = [], err = [];
// 第 3 个耳机座固定焊盘：顶层贴片焊盘，无孔、无网络
let p9 = null;
try {
  p9 = await eda.pcb_PrimitivePad.create(1, '9', 82.3801 * M, 10.2794 * M, 0,
    ['ELLIPSE', 66.9, 66.9], '', null, 0, 0, 0, false, 0);
  log.push({ pad9: (p9 && p9.getState_PrimitiveId) ? p9.getState_PrimitiveId() : 'ok' });
} catch (e) { err.push({ op: 'createPad9', e: String(e).slice(0, 200) }); }
await new Promise(r => setTimeout(r, 400));
const all = await eda.pcb_PrimitivePad.getAll();
log.push({ totalPads: all.length });
return { log, err };
