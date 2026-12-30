const log=[];
const pours=await eda.pcb_PrimitivePour.getAll();
for(const p of pours){ try{ await eda.pcb_PrimitivePour.delete(p.primitiveId); log.push({delPour:p.primitiveId}); }catch(e){ log.push({e:String(e).slice(0,80)}); } }
await new Promise(r=>setTimeout(r,1500));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){ log.push('rb err'); }
await new Promise(r=>setTimeout(r,4000));
const d=await eda.pcb_Drc.checkDetailed({});
const kinds={}; for(const x of (d.violations||[])){const k=x.errorType+'|'+x.ruleName; kinds[k]=(kinds[k]||0)+1;}
return {log, nPour:(await eda.pcb_PrimitivePour.getAll()).length, drc:d.totalCount, kinds};
