const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const at = (p, q, t=0.3) => Math.abs(p[0]-q[0])<t && Math.abs(p[1]-q[1])<t;
const pts = [[33.38,49.39],[33.63,35.69],[33.46,35.86],[8.62,38.1],[19.29,31.75],[17.29,31.75],[14.97,31.75]];
const res = {};
for (const p of pts) {
  res[p.join(',')] = lines.filter(l=>at([l.startX/M,l.startY/M],p)||at([l.endX/M,l.endY/M],p))
    .map(l=>({net:l.net, layer:l.layer, w:l.lineWidth, s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)], e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
}
// VSYS 全部走线
res.vsystraces = lines.filter(l=>l.net==='VSYS').map(l=>({layer:l.layer,w:l.lineWidth,s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)],e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
return res;
