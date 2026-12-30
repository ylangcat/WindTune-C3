const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
// 删掉旧的 U2 端小块，改用一整块覆盖 45° 斜段（避免旋转矩形的不确定性）
for(const r of await eda.pcb_PrimitiveRegion.getAll()){
  if(r.regionName==='RF_U2_END'){ try{ await eda.pcb_PrimitiveRegion.delete(r.primitiveId); log.push('del RF_U2_END'); }catch(e){} }
}
await new Promise(z=>setTimeout(z,400));
try{
  const cp=await eda.pcb_MathPolygon.createComplexPolygon(['R',X(85.99),X(45.80),X(4.21),X(4.50),0,0]);
  await eda.pcb_PrimitiveRegion.create(12, cp, [6,7], 'RF_DIAG_BLOCK', 10, false);
  log.push('mk RF_DIAG_BLOCK');
}catch(e){ err.push(String(e).slice(0,80)); }
await new Promise(z=>setTimeout(z,500));
const regs=await eda.pcb_PrimitiveRegion.getAll();
return {log,err,n:regs.length,list:regs.map(r=>({nm:r.regionName,poly:r.complexPolygon&&r.complexPolygon.polygon}))};
