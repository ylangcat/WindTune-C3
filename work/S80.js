const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(3);
const log=[],err=[];
const near=(a,b)=>Math.abs(a-b)<0.03;
let lines=await eda.pcb_PrimitiveLine.getAll();
const DEL=[['+5V',2,70.251,4.5,70.251,9.079],['+5V',2,70.251,9.079,60.782,18.547]];
for(const [net,lay,x1,y1,x2,y2] of DEL){
  let hit=null;
  for(const l of lines){
    if((l.net||'')!==net||l.layer!==lay) continue;
    const A=near(mm(l.startX),x1)&&near(mm(l.startY),y1)&&near(mm(l.endX),x2)&&near(mm(l.endY),y2);
    const B=near(mm(l.startX),x2)&&near(mm(l.startY),y2)&&near(mm(l.endX),x1)&&near(mm(l.endY),y1);
    if(A||B){ hit=l; break; }
  }
  if(!hit){ err.push('miss '+net+' '+x1+','+y1); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(hit.primitiveId); log.push('del '+hit.primitiveId.slice(0,8)); }catch(e){ err.push('del '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,120));
}
const NEW=[['+5V',2,70.251,4.5,70.251,9.079,0.80],
           ['+5V',2,70.251,9.079,69.751,9.079,0.61],
           ['+5V',2,69.751,9.079,60.283,18.547,0.61],
           ['+5V',2,60.283,18.547,60.782,18.547,0.61]];
for(const [net,lay,x1,y1,x2,y2,w] of NEW){
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
       log.push('mk '+((r&&r.getState_PrimitiveId)?r.getState_PrimitiveId().slice(0,8):'ok'));
  }catch(e){ err.push('mk '+net+' '+String(e&&e.message||e).slice(0,100)); }
  await new Promise(z=>setTimeout(z,120));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
