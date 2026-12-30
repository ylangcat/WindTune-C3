const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(4);
const eq=(a,b)=>Math.abs(a-b)<0.06;
const log=[], err=[];
let lines=await eda.pcb_PrimitiveLine.getAll();
const findL=(net,L,x1,y1,x2,y2)=>lines.find(o=>o.net===net && o.layer===L &&
  eq(o.startX/M,x1)&&eq(o.startY/M,y1)&&eq(o.endX/M,x2)&&eq(o.endY/M,y2));

// C22 GND：y=6.95 压到 C22.1(+5V, 顶缘 6.696)，抬到 y=7.12 并收窄到 0.4
const A=findL('GND',1, 76.949,6.096, 76.949,6.950);
const B=findL('GND',1, 76.949,6.950, 63.360,6.950);
if(!A||!B){ err.push('C22 GND seg miss A='+!!A+' B='+!!B); }
else{
  try{ await eda.pcb_PrimitiveLine.modify(A.primitiveId,{endY:X(7.120),lineWidth:X(0.4)}); log.push('A -> y7.12 w0.4'); }
  catch(e){ err.push('A '+String(e).slice(0,70)); }
  try{ await eda.pcb_PrimitiveLine.modify(B.primitiveId,{startY:X(7.120),endY:X(7.120),lineWidth:X(0.4)}); log.push('B -> y7.12 w0.4'); }
  catch(e){ err.push('B '+String(e).slice(0,70)); }
}
return {log,err};
