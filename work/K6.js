const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const TARGET=[[89.380,10.279],[91.879,10.279],[77.381,10.279],[79.880,10.279],
              [74.381,25.281],[77.381,25.281],[88.880,25.281],[91.879,25.281]];
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const ids=[];
for(const [px,py] of TARGET){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.03 && Math.abs(p.y/M-py)<0.03);
  if(m.length!==1){ err.push('loc '+px+','+py+' hit '+m.length); continue; }
  ids.push({id:m[0].primitiveId, n:m[0].padNumber, net:m[0].net, pad:JSON.stringify(m[0].pad)});
}
for(const o of ids){
  try{ await eda.pcb_PrimitivePad.delete(o.id); log.push('del '+o.n); }
  catch(e){ err.push('del '+o.n+': '+String(e).slice(0,90)); }
  await sleep(200);
}
await sleep(800);
const all=await eda.pcb_PrimitivePad.getAll()||[];
return {deleted:ids, log, err, totalAfter:all.length};
