const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => v*M;
const lines0 = await eda.pcb_PrimitiveLine.getAll();
let del=0;
for (const l of lines0.filter(l=>l.net==='BAT_NEG')) { await eda.pcb_PrimitiveLine.delete(l.primitiveId); del++; }
const mk = async (x1,y1,x2,y2) => { try { await eda.pcb_PrimitiveLine.create('BAT_NEG', 1, mm(x1),mm(y1),mm(x2),mm(y2), 20); return 'ok'; } catch(e){ return String(e).slice(0,80); } };
const res = [];
res.push(await mk(7.62,38.10, 7.62,35.00));
res.push(await mk(7.62,35.00, 20.00,35.00));
res.push(await mk(20.00,35.00, 20.00,44.25));
res.push(await mk(20.00,44.25, 28.23,44.25));
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1000));
return { deleted:del, res };
