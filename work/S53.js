const log=[],err=[];
try{ await eda.pcb_PrimitiveLine.delete('e558bc18b7b0e7d2'); log.push('del e558bc18'); }catch(e){ err.push(String(e).slice(0,120)); }
await new Promise(z=>setTimeout(z,300));
await eda.pcb_Document.save();
return {log,err};
