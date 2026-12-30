const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
// 1) ANT 馈线 0.25 -> 0.50mm
const MIL=19.685; // 0.5mm
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if((l.net||'')!=='ANT') continue;
  const w=+(l.lineWidth/M).toFixed(4);
  if(Math.abs(w-0.25)<0.02){
    try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,{lineWidth:MIL});
         log.push('widen ANT '+l.primitiveId.slice(0,8)+' '+w.toFixed(2)+'->0.50'); }
    catch(e){ err.push('widen '+l.primitiveId.slice(0,8)+': '+String(e).slice(0,60)); }
  }
}
await new Promise(z=>setTimeout(z,600));
// 2) 禁布区按 0.70 半宽重画（仅顶层 layer=1）
for(const r of await eda.pcb_PrimitiveRegion.getAll()){
  try{ await eda.pcb_PrimitiveRegion.delete(r.primitiveId); log.push('del '+r.primitiveId.slice(0,8)); }
  catch(e){ err.push('del: '+String(e).slice(0,50)); }
}
await new Promise(z=>setTimeout(z,700));
const POLYS=[
  ['RF_L1_FEED_U2', [[84.059,41.400],[87.083,41.400],[87.083,42.800],[84.059,42.800]]],
  ['RF_L1_FEED_DIAG',[[87.083,41.400],[89.983,44.300],[89.403,45.700],[87.083,42.800]]],
  ['RF_L1_FEED_J3',  [[89.403,45.700],[95.300,45.700],[95.300,44.300],[89.983,44.300]]]
];
for(const [nm,pts] of POLYS){
  try{
    const flat=[X(pts[0][0]),X(pts[0][1]),'L'];
    for(let i=1;i<pts.length;i++) flat.push(X(pts[i][0]),X(pts[i][1]));
    flat.push(X(pts[0][0]),X(pts[0][1]));
    const cp=await eda.pcb_MathPolygon.createComplexPolygon(flat);
    const r=await eda.pcb_PrimitiveRegion.create(1, cp, [6,7], nm, 10, false);
    log.push('mk '+nm+' id='+(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():'?'));
  }catch(e){ err.push('mk '+nm+': '+String(e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,500));
}
await new Promise(z=>setTimeout(z,500));
const g1=await eda.pcb_PrimitiveLine.getAll();
const g2=await eda.pcb_PrimitiveRegion.getAll();
await eda.pcb_Document.save();
return {log,err,
  ant:g1.filter(l=>(l.net||'')==='ANT').map(l=>+(l.lineWidth/M).toFixed(3)),
  regs:(g2||[]).length, layers:(g2||[]).map(r=>r.layer)};
