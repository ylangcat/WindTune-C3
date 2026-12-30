const log=[], err=[];
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('pour rebuild'); }catch(e){ err.push('pour: '+e); }
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ err.push('save: '+e); }
return {log,err};
