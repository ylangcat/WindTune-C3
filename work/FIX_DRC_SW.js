const M=39.3700787, out={log:[]};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const rec=[['d28acab286643a1c','ENC_SW',1,47.6,55.35,45.9,54.4],
           ['cf60759a103349c4','ENC_SW',2,45.9,54.4,45.9,23.6]];
for(const [id,net,L,x1,y1,x2,y2] of rec){
  try{ await eda.pcb_PrimitiveLine.delete([id]); out.log.push('del '+id); }catch(e){ out.log.push('delERR '+id); }
  await new Promise(r=>setTimeout(r,300));
  try{ const r=await eda.pcb_PrimitiveLine.create(net,L,x1*M,y1*M,x2*M,y2*M,0.25*M,false); out.log.push('new '+(r&&r.primitiveId)); }catch(e){ out.log.push('createERR '+String(e).slice(0,100)); }
  await new Promise(r=>setTimeout(r,300));
}
await new Promise(r=>setTimeout(r,800));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.log.push('rebuild'); }catch(e){ out.log.push('rebuildERR'); }
await new Promise(r=>setTimeout(r,18000));
const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
out.total=r.totalCount;
out.items=(r.violations||[]).map(v=>({e:v.errorType,o:v.obj1Type,id:v.obj1,x:+(v.position.x/M).toFixed(2),y:+(v.position.y/M).toFixed(2)}));
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,100); }
return out;
