const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const cx=11.43, cy=65.28, R=7.5;
const ls = [];
for (const l of lines) {
  const s=[l.startX/M,l.startY/M], e=[l.endX/M,l.endY/M];
  if (Math.hypot(s[0]-cx,s[1]-cy)<R || Math.hypot(e[0]-cx,e[1]-cy)<R)
    ls.push({id:l.primitiveId, net:l.net||'-', L:l.layer, w:l.lineWidth, s:[+s[0].toFixed(2),+s[1].toFixed(2)], e:[+e[0].toFixed(2),+e[1].toFixed(2)]});
}
// 该范围内还有哪些器件
const near = [];
for (const c of comps) {
  const x=c.x/M, y=c.y/M;
  if (Math.hypot(x-cx,y-cy)<14) near.push({d:c.designator, x:+x.toFixed(1), y:+y.toFixed(1)});
}
return { ls, near };
