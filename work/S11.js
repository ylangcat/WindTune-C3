const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(4);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const eq=(a,b)=>Math.abs(a-b)<0.05;
const log=[], err=[];

// ===== 补 +5V 断线：C5 +5V 脚 -> 过孔 -> L2 短跳 -> 过孔 -> L1 上引 -> 原有 via(90.40,29.03) =====
const VIAS=[
  ['+5V', 89.479, 10.550],
  ['+5V', 89.635, 12.200],
];
for(const [net,x,y] of VIAS){
  try{ const v=await eda.pcb_PrimitiveVia.create(net, X(x), X(y), 0.3*M, 0.6*M);
       log.push('via '+net+' '+x+','+y); }
  catch(e){ err.push('via '+x+','+y+' '+String(e).slice(0,60)); }
  await sleep(200);
}

const NEW=[
  ['+5V',1, 89.481,  9.900, 89.479, 10.550, 0.40],
  ['+5V',2, 89.479, 10.550, 89.635, 12.200, 0.60],
  ['+5V',1, 89.635, 12.200, 89.635, 29.030, 0.50],
  ['+5V',1, 89.635, 29.030, 90.400, 29.030, 0.50],
];
for(const [net,L,x1,y1,x2,y2,w] of NEW){
  try{ await eda.pcb_PrimitiveLine.create(net,L,X(x1),X(y1),X(x2),X(y2),X(w));
       log.push('line L'+L+' '+x1+','+y1+'->'+x2+','+y2); }
  catch(e){ err.push('line '+x1+','+y1+' '+String(e).slice(0,60)); }
  await sleep(180);
}

// ===== 删掉那截悬空的 L2 +5V 死铜 =====
let lines=await eda.pcb_PrimitiveLine.getAll();
for(const [x1,y1,x2,y2] of [[88.600,30.828,90.397,29.032]]){
  const l=lines.find(o=>o.net==='+5V' && o.layer===2 &&
    ((eq(o.startX/M,x1)&&eq(o.startY/M,y1)&&eq(o.endX/M,x2)&&eq(o.endY/M,y2)) ||
     (eq(o.startX/M,x2)&&eq(o.startY/M,y2)&&eq(o.endX/M,x1)&&eq(o.endY/M,y1))));
  if(!l){ err.push('del stub miss'); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del L2 stub'); }
  catch(e){ err.push('del stub '+String(e).slice(0,60)); }
}
await sleep(400);

const vias=(await eda.pcb_PrimitiveVia.getAll()).filter(v=>v.net==='+5V')
  .map(v=>({x:mm(v.x),y:mm(v.y)}));
return {log, err, vias};
