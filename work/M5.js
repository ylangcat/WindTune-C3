// 统计所有网络的线宽分布 + 长度
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll() || [];
const vias  = await eda.pcb_PrimitiveVia.getAll() || [];

const stat = {};
for (const l of lines) {
  const n = l.net || '(none)';
  if (!stat[n]) stat[n] = { widths: {}, len: 0, cnt: 0 };
  const w = +(l.lineWidth / M).toFixed(3);
  const key = w.toFixed(3);
  stat[n].widths[key] = (stat[n].widths[key] || 0) + 1;
  const dx = (l.endX - l.startX) / M, dy = (l.endY - l.startY) / M;
  stat[n].len += Math.hypot(dx, dy);
  stat[n].cnt++;
}
const out = Object.keys(stat).map(k => ({
  net: k, cnt: stat[k].cnt, len: +stat[k].len.toFixed(1), widths: stat[k].widths
})).sort((a, b) => b.len - a.len);

// 过孔尺寸
const vstat = {};
for (const v of vias) {
  const k = (v.net || '(none)') + '|' + v.holeDiameter + '|' + v.diameter;
  vstat[k] = (vstat[k] || 0) + 1;
}

// 电源/大电流网络明细
const power = ['+5V', '+3V3', 'VBAT', 'GND', 'SPK_L+', 'SPK_L-', 'SPK_R+', 'SPK_R-', 'VCC'];
const detail = {};
for (const p of power) {
  detail[p] = lines.filter(l => l.net === p).map(l => ({
    id: l.primitiveId, L: l.layer, w: +(l.lineWidth/M).toFixed(3),
    x1: +(l.startX/M).toFixed(2), y1: +(l.startY/M).toFixed(2),
    x2: +(l.endX/M).toFixed(2), y2: +(l.endY/M).toFixed(2),
    len: +Math.hypot((l.endX-l.startX)/M, (l.endY-l.startY)/M).toFixed(2)
  })).sort((a,b)=>a.w-b.w);
}

return { out, vstat, detail, lineCount: lines.length };
