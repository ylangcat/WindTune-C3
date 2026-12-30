const log=[];
for(const id of ['8da5a86972d224ca','be260ec85a35d288']){ try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id); }catch(e){ log.push(String(e).slice(0,60)); } }
await new Promise(r=>setTimeout(r,700));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787,mm=v=>+(v/U).toFixed(2);
return {log, drc:d.totalCount, v:(d.violations||[]).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1Type,o2:x.obj2Type}))};