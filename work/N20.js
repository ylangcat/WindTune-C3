const M=39.3700787;
const del=[];
// 临时移除 3 条穿越射频区的 +5V（x=88.6 走廊）
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if(l.net!=='+5V') continue;
  const x1=l.startX/M,x2=l.endX/M,y1=l.startY/M,y2=l.endY/M;
  const near86=(Math.abs(x1-88.6)<0.05||Math.abs(x2-88.6)<0.05);
  const seg=(Math.abs(x1-89.9142)<0.1&&Math.abs(x2-88.6)<0.1)||(Math.abs(x1-88.6)<0.1&&Math.abs(x2-89.9142)<0.1);
  if(near86&&seg){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); del.push([x1,y1,x2,y2]); }catch(e){} }
}
await new Promise(z=>setTimeout(z,500));
return {del, n:(await eda.pcb_PrimitiveLine.getAll()).length};
