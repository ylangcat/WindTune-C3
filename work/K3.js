const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
// 目标：5 个游离 SMD 焊盘，位置保持不动，尺寸改成 1.7mm 圆
const TARGET=[[74.42,10.16],[62.29,34.00],[64.79,34.00],[67.29,34.00],[69.79,34.00]];
let pads=await eda.pcb_PrimitivePad.getAll()||[];
const ids=[];
for(const [px,py] of TARGET){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.03 && Math.abs(p.y/M-py)<0.03);
  if(m.length!==1){ err.push('定位 '+px+','+py+' 命中 '+m.length); continue; }
  ids.push({id:m[0].primitiveId, n:m[0].padNumber, net:m[0].net, at:[px,py], before:JSON.stringify(m[0].pad)});
}
log.push({ids});
for(const o of ids){
  try{ await eda.pcb_PrimitivePad.modify(o.id,{pad:['ELLIPSE',66.9,66.9]}); }
  catch(e){ err.push('pad '+o.n+': '+String(e).slice(0,120)); }
  await sleep(200);
}
await sleep(500);
// 把位置摆回原位（modify pad 可能触发重排）
for(const o of ids){
  try{ await eda.pcb_PrimitivePad.modify(o.id,{x:o.at[0]*M, y:o.at[1]*M}); }
  catch(e){ err.push('pos '+o.n+': '+String(e).slice(0,120)); }
  await sleep(200);
}
await sleep(600);
pads=await eda.pcb_PrimitivePad.getAll()||[];
const after=[];
for(const [px,py] of TARGET){
  const m=pads.filter(p=>Math.abs(p.x/M-px)<0.05 && Math.abs(p.y/M-py)<0.05);
  after.push({at:[px,py], hit:m.map(p=>({n:p.padNumber,net:p.net,pad:JSON.stringify(p.pad),x:+(p.x/M).toFixed(2),y:+(p.y/M).toFixed(2)}))});
}
return {log, err, after};
