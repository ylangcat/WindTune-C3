const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const out = { del:[], add:[] };
for (const l of lines.filter(l=>l.net==='BAT_NEG')) {
  try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); out.del.push('ok'); } catch(e){ out.del.push('x'); }
}
await new Promise(r=>setTimeout(r,500));
const arr = [[7.62,38.10,7.62,40.00],[7.62,40.00,24.00,40.00],[24.00,40.00,24.00,44.25],[24.00,44.25,28.23,44.25]];
for (const [x1,y1,x2,y2] of arr) {
  try { await eda.pcb_PrimitiveLine.create('BAT_NEG',1, x1*M,y1*M,x2*M,y2*M, 20); out.add.push('ok'); }
  catch(e){ out.add.push(String(e).slice(0,70)); }
}
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,900));
return out;
