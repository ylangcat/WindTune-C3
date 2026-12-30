const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 40000);
const hist=[];
let last=0, stable=0;
for (let i=0;i<20;i++) {
  await new Promise(r=>setTimeout(r, 1500));
  const lines = await eda.pcb_PrimitiveLine.getAll();
  const vias  = await eda.pcb_PrimitiveVia.getAll();
  hist.push([lines.length, vias.length]);
  if (lines.length===last) stable++; else { stable=0; last=lines.length; }
  if (lines.length>300 && vias.length>10 && stable>=2) break;
}
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias  = await eda.pcb_PrimitiveVia.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const stat={};
for (const l of lines) { const k=l.net||'(NC)'; (stat[k]=stat[k]||[]).push(Math.round(l.lineWidth*10)/10); }
const w={}; for (const k of Object.keys(stat)) w[k]=[...new Set(stat[k])].sort((a,b)=>a-b);
return { hist, nComp:comps.length, nLine:lines.length, nVia:vias.length, w };
