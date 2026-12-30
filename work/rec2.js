const PCB='5a0ce3175f7b723a';
const log=[];
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){ log.push('reb'); }
await new Promise(r=>setTimeout(r,5000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
try{ await eda.dmt_EditorControl.closeDocument(PCB); }catch(e){}
await new Promise(r=>setTimeout(r,2000));
try{ await eda.dmt_EditorControl.openDocument(PCB); }catch(e){}
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
const d=await eda.pcb_Drc.checkDetailed({});
const t={};for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type;t[k]=(t[k]||0)+1;}
const U=39.3700787,mm=v=>+(v/U).toFixed(2);
return {log, drc:d.totalCount, kinds:t, list:(d.violations||[]).slice(0,10).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1Type,o2:x.obj2Type}))};
