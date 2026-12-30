const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(4);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const eq=(a,b)=>Math.abs(a-b)<0.04;
const log=[], err=[];

// 要删的 5 段旧 MONO 冗余线（按实际坐标）
const DEL=[
  ['MONO',1, 74.882, 8.600, 75.005, 8.600],   // 悬空小残段
  ['MONO',1, 75.005, 8.600, 79.881, 8.600],   // 旧横线（左段）
  ['MONO',1, 79.881, 8.601, 80.275, 8.601],   // 旧横线残段
  ['MONO',1, 80.275, 8.601, 94.000, 8.601],   // 旧横线（右段）
  ['MONO',1, 94.000, 8.601, 94.000,11.200],   // 删除后即悬空的竖段
];

let lines=await eda.pcb_PrimitiveLine.getAll();
for(const [net,L,x1,y1,x2,y2] of DEL){
  const l=lines.find(o=>o.net===net && o.layer===L &&
    eq(o.startX/M,x1)&&eq(o.startY/M,y1)&&eq(o.endX/M,x2)&&eq(o.endY/M,y2));
  if(!l){ err.push('miss '+net+' '+x1+','+y1+'->'+x2+','+y2); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del '+x1+','+y1+'->'+x2+','+y2); }
  catch(e){ err.push('del err '+String(e).slice(0,60)); }
  await sleep(150);
}

await sleep(500);
const after=(await eda.pcb_PrimitiveLine.getAll()).filter(l=>l.net==='MONO'||l.net==='+5V'||l.net==='GND')
  .map(l=>({net:l.net,L:l.layer,w:mm(l.lineWidth),
    x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY)}))
  .filter(l=>l.x1>72&&l.x1<97&&l.y1>2&&l.y1<32 || l.x2>72&&l.x2<97&&l.y2>2&&l.y2<32);
return {err, log, n:after.length, lines:after};
