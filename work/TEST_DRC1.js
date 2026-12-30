const M=39.3700787, out={log:[]};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
// recreate ENC_B first stub line
try{ await eda.pcb_PrimitiveLine.delete(['3714b5bdccf352c2']); out.log.push('deleted'); }catch(e){ out.log.push('delERR '+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,300));
try{ const r=await eda.pcb_PrimitiveLine.create('ENC_B',1,47.6000*M,57.8900*M,45.0000*M,57.8900*M,0.25*M,false); out.log.push('created '+(r&&r.primitiveId)); }catch(e){ out.log.push('createERR '+String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,800));
const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
out.total=r.totalCount;
out.items=(r.violations||[]).map(v=>({e:v.errorType,o:v.obj1Type,id:v.obj1,x:+(v.position.x/M).toFixed(2),y:+(v.position.y/M).toFixed(2)}));
await eda.pcb_Document.save();
return out;
