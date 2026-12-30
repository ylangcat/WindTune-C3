const lines = await eda.pcb_PrimitiveLine.getAll();
const log = [];
// 功放输出：全部 <16mil 的提到 16mil
const SPK = ['SPK_L+','SPK_L-','SPK_R+','SPK_R-'];
let n=0;
for (const l of lines) {
  if (!SPK.includes(l.net)) continue;
  if (l.lineWidth >= 15.9) continue;
  try { await eda.pcb_PrimitiveLine.modify(l.primitiveId, { lineWidth: 16 }); n++; }
  catch(e) { log.push('FAIL '+l.net+' '+e.message); }
}
// +5V：<16mil 且长度>=4mm 的提到 20mil
let m=0;
for (const l of lines) {
  if (l.net !== '+5V') continue;
  if (l.lineWidth >= 15.9) continue;
  const len = Math.hypot(l.endX-l.startX, l.endY-l.startY)/39.3700787;
  if (len < 4) continue;
  try { await eda.pcb_PrimitiveLine.modify(l.primitiveId, { lineWidth: 20 }); m++;
        log.push('+5V '+len.toFixed(1)+'mm -> 20mil'); }
  catch(e) { log.push('FAIL +5V '+e.message); }
}
return { spkChanged: n, p5Changed: m, log };
