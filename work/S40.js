const U=39.3700787, mm=v=>+(v/U).toFixed(3), X=v=>+(v*U).toFixed(4);
const log=[], err=[];

// 1) 移动 C22 到 (71.000, 4.500)
const comps=await eda.pcb_PrimitiveComponent.getAll();
const c22=comps.find(c=>c.designator==='C22');
if(!c22){ err.push('C22 not found'); }
else{
  try{ await eda.pcb_PrimitiveComponent.modify(c22.primitiveId,{x:X(71.000), y:X(4.500)}); log.push('move C22 ok'); }
  catch(e){ err.push('move C22: '+String(e&&e.message||e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,400));
  const c=await eda.pcb_PrimitiveComponent.get(c22.primitiveId);
  log.push('C22 now '+mm(c.x)+','+mm(c.y));
}
await new Promise(z=>setTimeout(z,300));

// 2) 删除旧线段（按 net/L/端点匹配）
const DEL=[
 ['+5V',1,76.443,5.104,75.451,6.096],
 ['+5V',1,75.451,4.850,80.861,4.850],
 ['+5V',1,80.861,6.096,80.861,4.850],
 ['+5V',1,75.451,4.850,75.451,6.096],
 ['+5V',2,75.451,6.096,73.234,6.096],
 ['+5V',2,73.234,6.096,60.782,18.547],
 ['GND',1,76.949,6.096,76.949,6.950],
 ['GND',1,76.949,6.950,76.949,7.120],
 ['GND',1,76.950,6.096,77.636,6.782]
];
let lines=await eda.pcb_PrimitiveLine.getAll();
const near=(a,b)=>Math.abs(a-b)<0.02*U;
for(const [net,lay,x1,y1,x2,y2] of DEL){
  let hit=null;
  for(const l of lines){
    if((l.net||'')!==net || l.layer!==lay) continue;
    const a=near(l.startX,x1*U)&&near(l.startY,y1*U)&&near(l.endX,x2*U)&&near(l.endY,y2*U);
    const b=near(l.startX,x2*U)&&near(l.startY,y2*U)&&near(l.endX,x1*U)&&near(l.endY,y1*U);
    if(a||b){ hit=l; break; }
  }
  if(!hit){ err.push('miss '+net+' ('+x1+','+y1+')->('+x2+','+y2+')'); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(hit.primitiveId); log.push('del '+net+' '+hit.primitiveId.slice(0,8)); }
  catch(e){ err.push('del '+net+': '+String(e).slice(0,60)); }
  await new Promise(z=>setTimeout(z,120));
}
await new Promise(z=>setTimeout(z,400));

// 3) 新建线段
const NEW=[
 ['+5V',1,70.251,4.500,70.251,2.200,0.6],
 ['+5V',1,70.251,2.200,80.861,2.200,0.6],
 ['+5V',1,80.861,2.200,80.861,6.096,0.6],
 ['+5V',2,70.251,4.500,70.251,9.079,0.432],
 ['+5V',2,70.251,9.079,60.782,18.547,0.432],
 ['GND',1,71.749,4.500,71.749,7.120,0.5],
 ['GND',1,77.636,6.782,77.636,7.120,0.5],
 ['GND',1,77.636,7.120,76.949,7.120,0.5]
];
for(const [net,lay,x1,y1,x2,y2,w] of NEW){
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
       log.push('mk '+net+' L'+lay+' '+(r&&r.getState_PrimitiveId?r.getState_PrimitiveId().slice(0,8):'ok'));
  }catch(e){ err.push('mk '+net+' '+String(e&&e.message||e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,120));
}
await new Promise(z=>setTimeout(z,400));

// 4) 核对 C22 焊盘
const pads=(await eda.pcb_PrimitivePad.getAll()).filter(p=>{
  const d=Math.hypot(mm(p.x)-71.0, mm(p.y)-4.5); return d<1.2;
});
const outPads=pads.map(p=>({n:String(p.padNumber),net:p.net,x:mm(p.x),y:mm(p.y),pad:p.pad,hole:p.hole}));
await eda.pcb_Document.save();
return {log,err,outPads};
