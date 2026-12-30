const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
// 1) 删除穿过射频线的底层 GND 支线
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if(l.net!=='GND'||l.layer!==2) continue;
  const x1=l.startX/M, x2=l.endX/M, y1=l.startY/M, y2=l.endY/M;
  if(Math.abs(x1-91.4603)<0.05 && Math.abs(x2-91.4603)<0.05 && Math.abs(Math.abs(y1-y2)-5.08)<0.2){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del GND L2 @91.46'); }
    catch(e){ err.push('del '+String(e).slice(0,60)); }
  }
}
// 2) 清掉旧 keepout
for(const r of await eda.pcb_PrimitiveRegion.getAll()){
  try{ await eda.pcb_PrimitiveRegion.delete(r.primitiveId); log.push('del region'); }catch(e){ err.push('dR '+String(e).slice(0,50)); }
}
await new Promise(z=>setTimeout(z,400));
// 3) 沿 ANT 走线做 4 块禁布区   R: x,y=顶边左上角, 向 -y 展开
const SPEC=[
  ['RF_J3_PAD', 92.70, 46.30, 2.60, 2.60],
  ['RF_HORIZ',  89.69, 45.80, 4.31, 1.60],
  ['RF_U2_END', 86.10, 42.90, 0.78, 1.60],
];
for(const s of SPEC){
  try{
    const cp=await eda.pcb_MathPolygon.createComplexPolygon(['R',X(s[1]),X(s[2]),X(s[3]),X(s[4]),0,0]);
    await eda.pcb_PrimitiveRegion.create(12, cp, [6,7], s[0], 10, false);
    log.push('mk '+s[0]);
  }catch(e){ err.push(s[0]+' '+String(e).slice(0,70)); }
}
try{
  const cp=await eda.pcb_MathPolygon.createComplexPolygon([X(90.259),X(44.434),'L',X(87.359),X(41.534),X(86.227),X(42.666),X(89.128),X(45.566)]);
  await eda.pcb_PrimitiveRegion.create(12, cp, [6,7], 'RF_DIAG', 10, false);
  log.push('mk RF_DIAG');
}catch(e){ err.push('RF_DIAG '+String(e).slice(0,70)); }
await new Promise(z=>setTimeout(z,600));
const regs=await eda.pcb_PrimitiveRegion.getAll();
return {log,err,n:regs.length,regs:regs.map(r=>({name:r.regionName,L:r.layer,poly:r.complexPolygon&&r.complexPolygon.polygon}))};
