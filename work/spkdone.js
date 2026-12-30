const log=[];
try { await eda.pcb_PrimitiveLine.delete('92a0b62a5fc45a0e'); log.push('zero-len del ok'); }
catch(e){ log.push('zero ERR '+e.message); }
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch(e){}
await new Promise(r=>setTimeout(r,1200));
try { await eda.pcb_Document.save(); log.push('SAVED'); } catch(e){ log.push('save ERR '+e.message); }
await new Promise(r=>setTimeout(r,2500));
const runs=[];
for (let i=0;i<3;i++){
  let d=null; try { d=await eda.pcb_Drc.checkDetailed({}); } catch(e){}
  runs.push([d&&d.state, d&&d.totalCount, ((d&&d.violations)||[]).map(x=>x.errorType+' '+x.obj1+'/'+x.obj2)]);
  await new Promise(r=>setTimeout(r,1200));
}
return { log, runs };
