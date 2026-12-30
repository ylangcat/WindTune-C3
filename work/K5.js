const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const TARGET=[
  [89.380,10.279],[91.879,10.279],[77.381,10.279],[79.880,10.279],
  [74.381,25.281],[77.381,25.281],[88.880,25.281],[91.879,25.281],
  [74.42,10.16]
];
let pads=await eda.pcb_PrimitivePad.getAll()||[];
const jobs=[];
for(const [px,py] of TARGET){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.03 && Math.abs(p.y/M-py)<0.03);
  if(m.length!==1){ err.push('定位 '+px+','+py+' 命中 '+m.length); continue; }
  jobs.push({id:m[0].primitiveId, n:m[0].padNumber, net:m[0].net, at:[px,py], before:JSON.stringify(m[0].pad)});
}
for(const j of jobs){
  try{ await eda.pcb_PrimitivePad.modify(j.id,{pad:['ELLIPSE',66.9,66.9]}); j.after='ok'; }
  catch(e){ err.push('pad '+j.n+': '+String(e).slice(0,100)); }
  await sleep(180);
}
await sleep(500);
// 位置校正
for(const j of jobs){
  try{ await eda.pcb_PrimitivePad.modify(j.id,{x:j.at[0]*M, y:j.at[1]*M}); }
  catch(e){ err.push('pos '+j.n+': '+String(e).slice(0,80)); }
  await sleep(150);
}
await sleep(700);
pads=await eda.pcb_PrimitivePad.getAll()||[];
const chk=[];
for(const j of jobs){
  const p=pads.find(z=>z.primitiveId===j.id);
  chk.push({n:j.n,net:j.net,pad:p?JSON.stringify(p.pad):'gone',x:p?+(p.x/M).toFixed(3):null,y:p?+(p.y/M).toFixed(3):null});
}
return {jobs:jobs.map(j=>({n:j.n,net:j.net,before:j.before})), err, chk};
