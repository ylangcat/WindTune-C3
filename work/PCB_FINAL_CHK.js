const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,2000));
let drc={};
try{ const r=await eda.pcb_Drc.checkDetailed({}); drc={total:r.total,cnt:r.cnt,first:(r.list||[]).slice(0,3).map(x=>x.errorType)}; }catch(e){ drc.err=String(e).slice(0,200); }
const comps=await eda.pcb_PrimitiveComponent.getAll();
const c26=comps.find(c=>c.designator==='C26');
const pads=await eda.pcb_PrimitivePad.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
return {drc, nComp:comps.length, c26:{x:c26.x,y:c26.y,rot:c26.rotation,uid:c26.uniqueId}, nPad:pads.length, nLine:lines.length, nVia:vias.length};
