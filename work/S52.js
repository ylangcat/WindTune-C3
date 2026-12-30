const U=39.3700787, X=v=>+(v*U).toFixed(4), mm=v=>+(v/U).toFixed(3);
const log=[],err=[];
const DEL=[
 ['+5V',2,95.346,56.791,88.600,50.045],
 ['SPK_R+',1,88.880,31.000,88.331,31.000],
 ['SPK_R-',1,94.200,25.281,94.200,27.175],
 ['GND',1,63.360,7.450,63.360,7.120],
 ['GND',1,71.749,4.500,71.749,7.120],
 ['GND',1,71.749,7.120,63.360,7.120],
 ['GND',1,77.636,6.782,77.636,7.120],
 ['GND',1,77.636,7.120,71.749,7.120],
 ['GND',1,63.360,7.120,63.360,7.060],
 ['GND',1,63.355,7.055,62.649,6.350]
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
  await new Promise(z=>setTimeout(z,100));
}
await new Promise(z=>setTimeout(z,300));
const NEW=[
 ['GND',1,71.749,4.501,71.749,6.500,0.5],
 ['GND',1,62.649,6.350,62.649,6.500,0.5],
 ['GND',1,62.649,6.500,71.749,6.500,0.5],
 ['GND',1,71.749,6.500,77.605,6.500,0.5],
 ['GND',1,77.605,6.500,77.605,8.385,0.5]
];
for(const [net,lay,x1,y1,x2,y2,w] of NEW){
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
       log.push('mk '+net+' '+(r&&r.getState_PrimitiveId?r.getState_PrimitiveId().slice(0,8):'ok'));
  }catch(e){ err.push('mk '+net+' '+String(e&&e.message||e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,120));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
