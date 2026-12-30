const log=[],err=[];
try{ await eda.pcb_PrimitiveLine.delete('edbe50e74fe2866b'); log.push('del edbe50e'); }catch(e){ err.push(String(e).slice(0,120)); }
await new Promise(z=>setTimeout(z,300));
await eda.pcb_Document.save();
return {log,err};
