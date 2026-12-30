const out={};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
out.comps=(await eda.pcb_PrimitiveComponent.getAll()||[]).length;
out.pads=(await eda.pcb_PrimitivePad.getAll()||[]).length;
out.lines=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
out.vias=(await eda.pcb_PrimitiveVia.getAll()||[]).length;
out.strs=(await eda.pcb_PrimitiveString.getAll()||[]).length;
let pours=await eda.pcb_PrimitivePour.getAll()||[];
out.pours=pours.map(p=>({id:p.primitiveId,net:p.net,L:p.layer}));
try{
  let pr=await eda.pcb_PrimitivePoured.getAll()||[];
  out.fills=pr.map(x=>{ const f=x.pourFills||[]; let cnt=0; for(const q of f){ cnt += (q.path&&q.path.complexPolygon&&q.path.complexPolygon.length)||0; } return {id:x.pourPrimitiveId, nFills:f.length, pathPts:cnt}; });
}catch(e){ out.fillErr=String(e).slice(0,200); }
out.regions=(await eda.pcb_PrimitiveRegion.getAll()||[]).length;
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saveErr=String(e).slice(0,100); }
return out;
