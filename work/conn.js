const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
// 收集所有线段端点
const ends = [];
for (const l of lines) { ends.push([l.startX, l.startY, l.net]); ends.push([l.endX, l.endY, l.net]); }
const tol = 0.15*M;
const padList = [];
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  for (const p of ps) if (p.net) padList.push({ d:c.designator, n:String(p.padNumber), net:p.net, x:p.x, y:p.y });
}
const unrouted = [];
for (const pad of padList) {
  let hit = false;
  for (const [x,y,net] of ends) {
    if (net !== pad.net) continue;
    if (Math.abs(x-pad.x) < tol && Math.abs(y-pad.y) < tol) { hit = true; break; }
  }
  if (!hit) unrouted.push({ d:pad.d, pad:pad.n, net:pad.net, at:[Math.round(pad.x/M*10)/10, Math.round(pad.y/M*10)/10] });
}
// 每个网络的线宽统计
const wstat = {};
for (const l of lines) { const k=l.net||'-'; wstat[k]=wstat[k]||[]; wstat[k].push(l.lineWidth); }
const widths = {};
for (const k in wstat) { const a=wstat[k]; widths[k] = { min:Math.min(...a), max:Math.max(...a), n:a.length, mmMin:+(Math.min(...a)*0.0254).toFixed(2) }; }
return { pads: padList.length, unroutedCount: unrouted.length, unrouted, widths };
