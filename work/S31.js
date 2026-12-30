const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
const old=['fca46fe05ef09b50','5fa01da188f64b2c','11694599a6bcb515'];
for(const id of old){
  try{ await eda.pcb_PrimitiveRegion.delete(id); log.push('del '+id.slice(0,8)); }
  catch(e){ err.push('del '+id.slice(0,8)+': '+String(e).slice(0,60)); }
}
await new Promise(z=>setTimeout(z,700));
const POLYS=[
  ['RF_L1_FEED_U2', [[84.059,41.525],[87.032,41.525],[87.032,43.150],[84.059,43.150]]],
  ['RF_L1_FEED_DIAG',[[87.032,41.525],[89.932,44.425],[89.454,45.575],[87.032,43.150]]],
  ['RF_L1_FEED_J3',  [[89.454,45.575],[95.300,45.575],[95.300,44.425],[89.932,44.425]]]
];
for(const [nm,pts] of POLYS){
  try{
    const flat=[X(pts[0][0]),X(pts[0][1]),'L'];
    for(let i=1;i<pts.length;i++) flat.push(X(pts[i][0]),X(pts[i][1]));
    flat.push(X(pts[0][0]),X(pts[0][1]));
    const cp=await eda.pcb_MathPolygon.createComplexPolygon(flat);
    const r=await eda.pcb_PrimitiveRegion.create(1, cp, [6,7], nm, 10, false);
    log.push('mk '+nm+' layer=1 id='+(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():'?'));
  }catch(e){ err.push('mk '+nm+': '+String(e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,500));
}
await new Promise(z=>setTimeout(z,500));
const g=await eda.pcb_PrimitiveRegion.getAll();
await eda.pcb_Document.save();
return {log,err,n:(g||[]).length,layers:(g||[]).map(r=>r.layer)};
