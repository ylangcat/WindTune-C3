const PCB='5a0ce3175f7b723a';
const log=[];
await eda.pcb_Document.save();
await eda.dmt_EditorControl.closeDocument(PCB);
await new Promise(r=>setTimeout(r,2200));
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,6000));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuilt'); }catch(e){ log.push('rbErr'); }
await new Promise(r=>setTimeout(r,12000));
await eda.pcb_Document.save();
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const kinds={}; for(const x of (d.violations||[])){const k=x.errorType+'|'+x.ruleName;kinds[k]=(kinds[k]||0)+1;}
return {log, drc:d.totalCount, kinds, v:(d.violations||[]).map(x=>({e:x.errorType,r:x.ruleName,x:mm(x.position.x),y:mm(x.position.y),t1:x.obj1Type,t2:x.obj2Type}))};
