const log=[],err=[];
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); }catch(e){ err.push('rebuild '+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,17000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ err.push('save '+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,1500));
const ps=await eda.pcb_PrimitivePour.getAll();
return {log,err,pours:ps.map(p=>({net:p.net,L:p.layer,id:p.primitiveId}))};
