const PCB='5a0ce3175f7b723a', M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const out={steps:[]};
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.steps.push('rebuild'); }catch(e){ out.steps.push('rebuildERR '+String(e).slice(0,120)); }
await new Promise(r=>setTimeout(r,22000));
try{
  const dr=await eda.pcb_Drc.checkDetailed({includeGroups:false});
  out.drc=dr.totalCount;
  out.items=(dr.violations||[]).map(v=>({rule:v.ruleName,type:v.errorType,pos:v.position,o1:v.obj1,o1t:v.obj1Type,o2:v.obj2,o2t:v.obj2Type,clear:v.clearance,min:v.minDistance}));
}catch(e){ out.drcERR=String(e).slice(0,200); }
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,120); }
const ls=await eda.pcb_PrimitiveLine.getAll()||[];
out.counts={lines:ls.length,strs:(await eda.pcb_PrimitiveString.getAll()||[]).length,vias:(await eda.pcb_PrimitiveVia.getAll()||[]).length,pads:(await eda.pcb_PrimitivePad.getAll()||[]).length};
return out;
