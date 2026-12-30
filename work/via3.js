const M=39.3700787;
const log=[];
const pts=[[90.0,41.0],[90.0,49.0],[98.0,41.0],[98.0,49.0]];
for(const [x,y] of pts){
  try{ const r=await eda.pcb_PrimitiveVia.create('GND', x*M, y*M, 0.3*M, 0.6*M); log.push({x,y,id:r&&r.primitiveId}); }
  catch(e){ log.push({x,y,e:String(e).slice(0,100)}); }
}
await new Promise(r=>setTimeout(r,800));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
return {log, nVia:(await eda.pcb_PrimitiveVia.getAll()).length, drc:d.totalCount, state:d.state,
  v:(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type}))};
