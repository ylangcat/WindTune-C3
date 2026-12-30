const M=39.3700787;
const log=[];
try{ await eda.pcb_PrimitiveVia.delete('54d04d1cefc86576'); log.push('del 90,41'); }catch(e){ log.push({e:String(e).slice(0,80)}); }
try{ const r=await eda.pcb_PrimitiveVia.create('GND', 89.0*M, 47.0*M, 0.3*M, 0.6*M); log.push({new:r&&r.primitiveId}); }catch(e){ log.push({e:String(e).slice(0,80)}); }
await new Promise(r=>setTimeout(r,800));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
return {log, nVia:(await eda.pcb_PrimitiveVia.getAll()).length, drc:d.totalCount, state:d.state,
  v:(d.violations||[]).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1Type,o2:x.obj2Type,md:x.minDistance,c:x.clearance}))};
