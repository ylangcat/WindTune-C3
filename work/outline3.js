const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,700));
const M = 39.3700787, W = 100*M, H = 70*M;
const segs = [[0,0,W,0],[W,0,W,H],[W,H,0,H],[0,H,0,0]];
const res = [];
for (const [x1,y1,x2,y2] of segs) {
  try { const r = await eda.pcb_PrimitiveLine.create({ net:'', layer:11, startX:x1, startY:y1, endX:x2, endY:y2, lineWidth:5 }); res.push(!!r); }
  catch(e) { res.push(String(e).slice(0,60)); }
}
await eda.pcb_Document.save().catch(()=>{});
return { res };
