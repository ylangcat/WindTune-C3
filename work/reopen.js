const PCB='5a0ce3175f7b723a';
const log=[];
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
try{ await eda.dmt_EditorControl.closeDocument(PCB); log.push('closed'); }catch(e){ log.push({e1:String(e).slice(0,80)}); }
await new Promise(r=>setTimeout(r,2500));
try{ await eda.dmt_EditorControl.openDocument(PCB); log.push('opened'); }catch(e){ log.push({e2:String(e).slice(0,80)}); }
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
const d=await eda.pcb_Drc.checkDetailed({});
const t={};for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type;t[k]=(t[k]||0)+1;}
return {log, drc:d.totalCount, kinds:t};
