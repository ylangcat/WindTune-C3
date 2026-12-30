const log=[],err=[];
const ids=['e4fc1a8ab4b3cfd6','1e14a3b315187abf','f01b55e93ad08308','4268ade3762965b1'];
const lines=await eda.pcb_PrimitiveLine.getAll();
for(const id of ids){
  const l=lines.find(x=>x.primitiveId===id);
  if(!l){ err.push('miss '+id); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+l.net+' '+id+' w'+ (l.width||'')); }catch(e){ err.push('del '+id+' '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,150));
}
await new Promise(z=>setTimeout(z,300));
await eda.pcb_Document.save();
return {log,err};
