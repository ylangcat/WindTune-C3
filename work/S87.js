const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(3);
const log=[],err=[];
const SPK=[['SPK_L+',62.291],['SPK_L-',64.790],['SPK_R+',67.290],['SPK_R-',69.789]];
const near=(a,b)=>Math.abs(a-b)<0.04;
// delete old short lines (34.0004 -> 36.8)
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  const n=l.net||'';
  if(!SPK.some(s=>s[0]===n) || l.layer!==1) continue;
  for(const [net,x] of SPK){
    if(n!==net) continue;
    const a=near(mm(l.startX),x)&&near(mm(l.startY),34.0004)&&near(mm(l.endX),x)&&near(mm(l.endY),36.8);
    const b=near(mm(l.endX),x)&&near(mm(l.endY),34.0004)&&near(mm(l.startX),x)&&near(mm(l.startY),36.8);
    if(a||b){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del line '+net+' '+l.primitiveId.slice(0,8)); }catch(e){ err.push(String(e).slice(0,80)); } await new Promise(z=>setTimeout(z,120)); }
  }
}
// delete old vias at y=36.8
for(const v of await eda.pcb_PrimitiveVia.getAll()){
  const n=v.net||'';
  if(!SPK.some(s=>s[0]===n)) continue;
  if(near(mm(v.y),36.8) && SPK.some(s=>s[0]===n && near(mm(v.x),s[1]))){
    try{ await eda.pcb_PrimitiveVia.delete(v.primitiveId); log.push('del via '+n+' '+v.primitiveId.slice(0,8)); }catch(e){ err.push(String(e).slice(0,80)); }
    await new Promise(z=>setTimeout(z,120));
  }
}
// recreate at y=36.0
const YV=36.0;
for(const [net,x] of SPK){
  try{ const l=await eda.pcb_PrimitiveLine.create(net,1,X(x),X(34.0004),X(x),X(YV),X(0.5),false); log.push('mk line '+net); }catch(e){ err.push('mk line '+net+' '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,130));
  try{ const v=await eda.pcb_PrimitiveVia.create(net,X(x),X(YV),X(0.4),X(0.8)); log.push('mk via '+net); }catch(e){ err.push('mk via '+net+' '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,130));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
