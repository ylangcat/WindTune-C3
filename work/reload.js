const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r, 3000));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias  = await eda.pcb_PrimitiveVia.getAll();
const pours = await eda.pcb_PrimitivePour.getAll();
const stat = {};
for (const l of lines) { const k=l.net||'(NC)'; (stat[k]=stat[k]||[]).push(Math.round(l.lineWidth*10)/10); }
const w = {};
for (const k of Object.keys(stat)) w[k]=[...new Set(stat[k])].sort((a,b)=>a-b);
return { nComp:comps.length, nLine:lines.length, nVia:vias.length, nPour:pours.length, w };
