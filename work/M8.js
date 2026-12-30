// 重试失败线 + 核对线数量
const M = 39.3700787;
const TARGET = {
  'GND': 0.60, '+5V': 0.80, '+3V3': 0.70,
  'VSYS': 1.00, 'VBAT': 1.00, 'VBAT_PROT': 1.00, 'BAT_NEG': 0.80,
  'SPK_L+': 0.80, 'SPK_L-': 0.80, 'SPK_R+': 0.80, 'SPK_R-': 0.80
};
const badId = 'd365533805457009';
let lines = await eda.pcb_PrimitiveLine.getAll() || [];
const tgt = lines.find(l => l.primitiveId === badId);

let retry = null;
if (tgt) {
  const info = { net: tgt.net, w_mm: +(tgt.lineWidth/M).toFixed(3),
    x1: +(tgt.startX/M).toFixed(2), y1: +(tgt.startY/M).toFixed(2),
    x2: +(tgt.endX/M).toFixed(2), y2: +(tgt.endY/M).toFixed(2) };
  const want = TARGET[tgt.net];
  if (want && info.w_mm < want - 0.001) {
    try { await eda.pcb_PrimitiveLine.modify(badId, { lineWidth: want * M }); info.done = true; }
    catch (e) { info.done = false; info.err = String((e && e.message) || e); }
  } else { info.done = 'skip'; }
  retry = info;
}

lines = await eda.pcb_PrimitiveLine.getAll() || [];
const cnt = {};
let thin = [];
for (const l of lines) {
  cnt[l.net] = (cnt[l.net] || 0) + 1;
  const w = TARGET[l.net];
  if (w !== undefined && l.lineWidth/M < w - 0.001)
    thin.push({ net: l.net, w: +(l.lineWidth/M).toFixed(3),
      x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
      x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2) });
}
return { retry, lineCount: lines.length, perNet: cnt, stillThin: thin };
