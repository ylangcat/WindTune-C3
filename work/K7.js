const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));

// 1) 补建 pad5 (SPK_L-)
try{
  await eda.pcb_PrimitivePad.create(12,'5',74.381*M,25.281*M,0,['ELLIPSE',66.9,66.9],'SPK_L-',['ROUND',39.37],0,0,0,true,1);
  log.push('pad5 created');
}catch(e){ err.push('pad5: '+String(e).slice(0,120)); }
await sleep(400);

// 2) 5 个 SMD 焊盘：66.9mm 巨盘 -> 1.7mm 圆
const SMD=[[74.42,10.16],[62.29,34.00],[64.79,34.00],[67.29,34.00],[69.79,34.00]];
let pads=await eda.pcb_PrimitivePad.getAll()||[];
const jobs=[];
for(const [px,py] of SMD){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.05 && Math.abs(p.y/M-py)<0.05);
  if(m.length!==1){ err.push('loc '+px+','+py+' hit '+m.length); continue; }
  jobs.push({id:m[0].primitiveId, n:m[0].padNumber, net:m[0].net, at:[px,py], before:JSON.stringify(m[0].pad)});
}
for(const j of jobs){
  try{ await eda.pcb_PrimitivePad.modify(j.id,{pad:['ELLIPSE',1.699,66.9]}); }
  catch(e){ err.push('pad '+j.n+': '+String(e).slice(0,100)); }
  await sleep(180);
}
await sleep(500);
for(const j of jobs){
  try{ await eda.pcb_PrimitivePad.modify(j.id,{x:j.at[0]*M,y:j.at[1]*M}); }
  catch(e){ err.push('pos '+j.n+': '+String(e).slice(0,80)); }
  await sleep(140);
}
await sleep(700);

// 3) 全量核对
pads=await eda.pcb_PrimitivePad.getAll()||[];
const U3PTS=[[89.380,10.279],[91.879,10.279],[77.381,10.279],[79.880,10.279],[74.381,25.281],[77.381,25.281],[88.880,25.281],[91.879,25.281]];
const chk=[];
for(const [px,py] of [...U3PTS,...SMD]){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.05 && Math.abs(p.y/M-py)<0.05);
  chk.push({at:[px,py], got:m.map(p=>({n:p.padNumber,net:p.net,L:p.layer,pad:JSON.stringify(p.pad),x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)}))});
}
return {log, err, before:jobs.map(j=>({n:j.n,pad:j.before})), chk, total:pads.length};
