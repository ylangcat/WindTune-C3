const M=39.3700787, mm=v=>+(v/M).toFixed(3), log=[], err=[];
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if((l.net||'')==='SDA' && l.layer===1){
    const a=mm(l.startX),b=mm(l.startY),c=mm(l.endX),d=mm(l.endY);
    if(Math.abs(a-48.152)<0.05 && Math.abs(b-52.07)<0.05 && Math.abs(c-52.74)<0.05 && Math.abs(d-52.07)<0.05){
      try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del '+l.primitiveId.slice(0,8)); }catch(e){ err.push(String(e).slice(0,80)); }
    }
  }
}
await new Promise(r=>setTimeout(r,600));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); log.push('rebuild'); }catch(e){ err.push(String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,16000));
await eda.pcb_Document.save();
return {log,err};
