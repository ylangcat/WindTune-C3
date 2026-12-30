const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(4);
const eq=(a,b)=>Math.abs(a-b)<0.05;
const log=[], err=[];
// C7 的 +5V 走线终点 21.59 距焊盘下缘(21.675) 差 0.085mm -> 延长到焊盘中心 22.352
const lines=await eda.pcb_PrimitiveLine.getAll();
const l=lines.find(o=>o.net==='+5V' && o.layer===1 &&
  eq(o.startX/M,39.640)&&eq(o.startY/M,20.920)&&eq(o.endX/M,39.640)&&eq(o.endY/M,21.590));
if(!l) err.push('C7 feed line not found');
else{
  try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,{endY:X(22.352)}); log.push('C7 +5V extended to 22.352'); }
  catch(e){ err.push('modify '+String(e).slice(0,80)); }
}
return {log,err};
