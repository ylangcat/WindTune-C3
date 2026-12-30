const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const cx=7.9, cy=35.0, R=3.5;
const pads = [], ls = [];
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  for (const p of ps) {
    const x=p.x/M, y=p.y/M;
    if (Math.hypot(x-cx,y-cy)<R) pads.push({d:c.designator, n:String(p.padNumber), net:p.net||'-', x:+x.toFixed(2), y:+y.toFixed(2)});
  }
}
for (const l of lines) {
  const s=[l.startX/M,l.startY/M], e=[l.endX/M,l.endY/M];
  if (Math.hypot(s[0]-cx,s[1]-cy)<R || Math.hypot(e[0]-cx,e[1]-cy)<R)
    ls.push({net:l.net||'-', L:l.layer, w:l.lineWidth, s:[+s[0].toFixed(2),+s[1].toFixed(2)], e:[+e[0].toFixed(2),+e[1].toFixed(2)]});
}
return { pads, ls };
