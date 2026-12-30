const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
// 删旧 keepout
for(const r of await eda.pcb_PrimitiveRegion.getAll()){
  try{ await eda.pcb_PrimitiveRegion.delete(r.primitiveId); log.push('del '+r.primitiveId); }
  catch(e){ err.push('del '+String(e).slice(0,60)); }
}
await new Promise(z=>setTimeout(z,500));
// 沿 ANT 走线 (94.0003,45.0012)->(89.6935,45)->(86.7934,42.0999)->(85.5091,42.1005) 的走廊
// R 语义: x,y = 左上角(笛卡尔Y向上)，矩形向 -y 展开
const rect=(x,ytop,w,h)=>['R',X(x),X(ytop),X(w),X(h),0,0];
const A=rect(92.70,46.30,2.60,2.60);          // J3.5 焊盘周围
const B=rect(89.69,45.80,4.31,1.60);          // 水平段
const D=rect(86.10,42.90,0.78,1.60);          // U2 天线脚端
// 斜段 45°，带宽 1.6mm（半宽 0.8）
const C=[X(90.259),X(44.434),'L',X(87.359),X(41.534),X(86.227),X(42.666),X(89.128),X(45.566)];
let cp=null;
try{ cp=await eda.pcb_MathPolygon.createComplexPolygon([A,B,C,D]); }
catch(e){ err.push('cp '+String(e).slice(0,100)); }
if(cp){
  try{
    await eda.pcb_PrimitiveRegion.create(12, cp, [6,7], 'RF_KEEPOUT_ANT', 10, false);
    log.push('created');
  }catch(e){ err.push('create '+String(e).slice(0,100)); }
}
await new Promise(z=>setTimeout(z,600));
const regs=await eda.pcb_PrimitiveRegion.getAll();
return {log,err,regs:regs.map(r=>({id:r.primitiveId,L:r.layer,rt:JSON.stringify(r.ruleType),poly:r.complexPolygon&&r.complexPolygon.polygon}))};
