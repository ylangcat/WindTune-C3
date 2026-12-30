const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(3);
const log=[],err=[];
const near=(a,b)=>Math.abs(a-b)<0.03;
// ---- 1. delete stray traces (other-actor C3/C24 feed + our C26 feeds)
let lines=await eda.pcb_PrimitiveLine.getAll();
const DEL_L=[
 ['+3V3',37.4269,62.23,37.4269,65.024],
 ['+3V3',37.4269,65.024,36.8503,65.024],
 ['+5V',97.9297,56.769,97.0788,56.769],
 ['+5V',95.58,53.8,95.58,56.4],
 ['+5V',95.58,56.4,96.431,56.4],
 ['GND',96.421,53.8,96.421,52.7],
];
for(const [net,x1,y1,x2,y2] of DEL_L){
  let hit=null;
  for(const l of lines){
    if((l.net||'')!==net) continue;
    const ax=mm(l.startX),ay=mm(l.startY),bx=mm(l.endX),by=mm(l.endY);
    if((near(ax,x1)&&near(ay,y1)&&near(bx,x2)&&near(by,y2))||(near(ax,x2)&&near(ay,y2)&&near(bx,x1)&&near(by,y1))){ hit=l; break; }
  }
  if(!hit){ err.push('miss line '+JSON.stringify([net,x1,y1,x2,y2])); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(hit.primitiveId); log.push('del line '+net+' '+hit.primitiveId.slice(0,8)); }catch(e){ err.push('del line '+String(e).slice(0,100)); }
  await new Promise(z=>setTimeout(z,120));
}
// ---- 2. delete via of C26(old)
let vias=await eda.pcb_PrimitiveVia.getAll();
for(const v of vias){
  if((v.net||'')==='GND' && Math.abs(v.x/M-96.421)<0.02 && Math.abs(v.y/M-52.7)<0.02){
    try{ await eda.pcb_PrimitiveVia.delete(v.primitiveId); log.push('del via '+v.primitiveId.slice(0,8)); }catch(e){ err.push('del via '+String(e).slice(0,100)); }
    await new Promise(z=>setTimeout(z,120));
  }
}
// ---- 3. delete C26 old (near D2)
let comps=await eda.pcb_PrimitiveComponent.getAll();
const c26=comps.find(c=>c.designator==='C26');
if(c26){
  try{ await eda.pcb_PrimitiveComponent.delete(c26.primitiveId); log.push('del comp C26 '+c26.primitiveId); }catch(e){ err.push('del C26 '+String(e).slice(0,150)); }
  await new Promise(z=>setTimeout(z,200));
} else err.push('no C26 found');
// ---- 4. move C3 back to (71.12,54.61)
const c3id='49f4dd990fe00587';
try{
  await eda.pcb_PrimitiveComponent.modify(c3id,{x:X(71.12),y:X(54.61)});
  const c3=await eda.pcb_PrimitiveComponent.get(c3id);
  log.push('C3 moved to '+mm(c3.x)+','+mm(c3.y));
  // fix designator attr pos
  const at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===c3id);
  const da=at.find(a=>a.key==='Designator');
  if(da){ await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:X(71.12),y:X(55.61)}); log.push('C3 da fixed'); }
  else err.push('C3 da missing');
}catch(e){ err.push('move C3 '+String(e).slice(0,150)); }
await new Promise(z=>setTimeout(z,200));
// ---- 5. rename C27 -> C26
comps=await eda.pcb_PrimitiveComponent.getAll();
const c27=comps.find(c=>c.designator==='C27');
if(c27){
  try{
    await eda.pcb_PrimitiveComponent.modify(c27.primitiveId,{designator:'C26'});
    const at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===c27.primitiveId);
    const da=at.find(a=>a.key==='Designator');
    if(da) await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{value:'C26'});
    log.push('renamed C27 -> C26 id='+c27.primitiveId);
  }catch(e){ err.push('rename C27 '+String(e).slice(0,150)); }
} else err.push('no C27 found');
await new Promise(z=>setTimeout(z,200));
// ---- 6. add GND via for moved C24 at (98.77,56.769) -> via (98.769,55.55)
try{
  const r=await eda.pcb_PrimitiveLine.create('GND',1,X(98.769),X(56.769),X(98.769),X(55.55),X(0.30),false);
  log.push('line GND for C24 via id='+(r&&r.primitiveId));
  await new Promise(z=>setTimeout(z,150));
  const v=await eda.pcb_PrimitiveVia.create('GND',X(98.769),X(55.55),X(0.3),X(0.6));
  log.push('via GND for C24 id='+(v&&v.primitiveId));
}catch(e){ err.push('C24 via '+String(e).slice(0,150)); }
await new Promise(z=>setTimeout(z,300));
// ---- readback
comps=await eda.pcb_PrimitiveComponent.getAll();
const outComps=comps.filter(c=>['C3','C24','C26','C27'].includes(c.designator)).map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation,id:c.primitiveId}));
log.push('comps count='+comps.length+' check='+JSON.stringify(outComps));
return {log,err};
