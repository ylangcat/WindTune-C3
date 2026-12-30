const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(3);
const log=[],err=[];
const near=(a,b)=>Math.abs(a-b)<0.03;
// 1) pad net changes on U1 (x=48.7502 col)
let pads=await eda.pcb_PrimitivePad.getAll();
const PCH=[['SDA',54.61],['SCL',46.99],['',52.07],['',49.53]];
for(const [net,y] of PCH){
  const p=pads.find(p=>Math.abs(p.x-48.7502*M)<1 && Math.abs(p.y-y*M)<1);
  if(!p){ err.push('miss pad y='+y); continue; }
  try{ await eda.pcb_PrimitivePad.modify(p.primitiveId,{net}); const a=await eda.pcb_PrimitivePad.get(p.primitiveId); log.push('pad y'+y+' -> "'+a.net+'"'); }
  catch(e){ err.push('pad '+y+': '+String(e&&e.message||e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,120));
}
// 2) delete old segments
let lines=await eda.pcb_PrimitiveLine.getAll();
const DEL=[['SCL',47.067,49.530,48.750,49.530],['SDA',41.850,58.373,48.152,52.070],['SDA',48.152,52.070,48.750,52.070],
           ['SDA',60.221,52.070,48.750,52.070],['SCL',48.750,49.530,50.433,49.530],['SCL',50.433,49.530,51.745,48.219]];
for(const [net,x1,y1,x2,y2] of DEL){
  let hit=null;
  for(const l of lines){
    if((l.net||'')!==net||l.layer!==1) continue;
    const A=near(mm(l.startX),x1)&&near(mm(l.startY),y1)&&near(mm(l.endX),x2)&&near(mm(l.endY),y2);
    const B=near(mm(l.startX),x2)&&near(mm(l.startY),y2)&&near(mm(l.endX),x1)&&near(mm(l.endY),y1);
    if(A||B){ hit=l; break; }
  }
  if(!hit){ err.push('miss line '+net+' '+x1+','+y1); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(hit.primitiveId); log.push('del '+hit.primitiveId.slice(0,8)); }catch(e){ err.push('del '+net+': '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,100));
}
// 3) create new segments
const NEW=[['SDA',1,41.850,58.373,45.613,54.610,0.25],
 ['SDA',1,45.613,54.610,48.750,54.610,0.25],
 ['SDA',1,48.750,54.610,50.200,54.610,0.25],
 ['SDA',1,50.200,54.610,52.740,52.070,0.25],
 ['SDA',1,52.740,52.070,60.221,52.070,0.25],
 ['SCL',1,47.067,49.530,47.000,49.530,0.25],
 ['SCL',1,47.000,49.530,47.000,47.600,0.25],
 ['SCL',1,47.000,47.600,47.610,46.990,0.25],
 ['SCL',1,47.610,46.990,48.750,46.990,0.25],
 ['SCL',1,48.750,46.990,50.433,46.990,0.25],
 ['SCL',1,50.433,46.990,50.433,48.219,0.25],
 ['SCL',1,50.433,48.219,51.745,48.219,0.25]];
for(const [net,lay,x1,y1,x2,y2,w] of NEW){
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
       log.push('mk '+net+' '+((r&&r.getState_PrimitiveId)?r.getState_PrimitiveId().slice(0,8):'ok')); }
  catch(e){ err.push('mk '+net+' '+String(e&&e.message||e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,110));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
