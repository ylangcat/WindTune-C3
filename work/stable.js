const log=[];
try { await eda.pcb_Document.save(); log.push('save ok'); } catch(e){ log.push('save ERR '+e.message); }
await new Promise(r=>setTimeout(r,2500));
let stable=0, last=-1;
for (let i=0;i<25;i++){
  await new Promise(r=>setTimeout(r,1300));
  const L = await eda.pcb_PrimitiveLine.getAll();
  const V = await eda.pcb_PrimitiveVia.getAll();
  if (L.length===last && L.length>320 && V.length>12) stable++; else { stable=0; last=L.length; }
  if (stable>=3) break;
}
const lines = await eda.pcb_PrimitiveLine.getAll();
const vias  = await eda.pcb_PrimitiveVia.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const stat={}; for (const l of lines){const k=l.net||'(NC)';(stat[k]=stat[k]||[]).push(Math.round(l.lineWidth*10)/10);}
const w={}; for (const k of Object.keys(stat)) w[k]=[...new Set(stat[k])].sort((a,b)=>a-b);
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){ det={err:e.message}; }
return { log, nComp:comps.length, nLine:lines.length, nVia:vias.length, w,
  drc:{state:det&&det.state, total:det&&det.totalCount, err:det&&det.err} };
