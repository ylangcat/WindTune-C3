const log=[],err=[];
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); }catch(e){ err.push('rebuild '+String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,18000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ err.push('save '+String(e).slice(0,100)); }
await new Promise(r=>setTimeout(r,1500));
return {log,err};
