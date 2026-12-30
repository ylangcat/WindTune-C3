const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const id='198734b49709bdf5'; // pad 9
const rd=async()=>{ const a=await eda.pcb_PrimitivePad.getAll()||[]; const p=a.find(z=>z.primitiveId===id); return p?JSON.stringify(p.pad):'gone'; };
log.push({t0:await rd()});
for(const trial of [
  ['ELLIPSE',1.699,66.9],
  ['ELLIPSE',39.37,66.9],
  ['ELLIPSE',66.8,66.9],
]){
  try{
    await eda.pcb_PrimitivePad.modify(id,{pad:trial});
    await sleep(350);
    log.push({try:JSON.stringify(trial), got:await rd()});
  }catch(e){ err.push({try:JSON.stringify(trial), e:String(e).slice(0,120)}); }
}
const a=await eda.pcb_PrimitivePad.getAll()||[];
const p=a.find(z=>z.primitiveId===id);
log.push({finalPos:p?[+(p.x/M).toFixed(3),+(p.y/M).toFixed(3)]:null});
return {log,err};
