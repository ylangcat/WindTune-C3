const M=39.3700787, PCB='5a0ce3175f7b723a', out={};
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const all=await eda.pcb_PrimitiveString.getAll()||[];
const old=all.find(s=>s.text==='TIANYI FM · C3');
out.found=old?{id:old.primitiveId,x:+(old.x/M).toFixed(2),y:+(old.y/M).toFixed(2)}:null;
if(old){ try{ await eda.pcb_PrimitiveString.delete(old.primitiveId); }catch(e){ out.delErr=String(e).slice(0,100); } }
await new Promise(r=>setTimeout(r,300));
try{ const r=await eda.pcb_PrimitiveString.create(3,15.5*M,0.55*M,'TIANYI FM · C3','default',2.6*M,0.20*M,3,0,false,0,false,false); out.created=r&&r.primitiveId; }catch(e){ out.createErr=String(e).slice(0,150); }
out.total=(await eda.pcb_PrimitiveString.getAll()||[]).length;
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,80); }
return out;
