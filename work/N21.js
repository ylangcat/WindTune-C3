const M=39.3700787, X=v=>v*M;
const log=[], err=[];
// 新路径：贴板右侧绕开 SMA 座与射频走线（全部 L2）
const P=[
  [95.3463,56.7910, 96.9000,55.2373],
  [96.9000,55.2373, 98.6000,53.5373],
  [98.6000,53.5373, 98.6000,39.0000],
  [98.6000,39.0000, 90.3966,39.0000],
  [90.3966,39.0000, 90.3966,29.0319],
];
for(const s of P){
  try{ await eda.pcb_PrimitiveLine.create('+5V',2,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.8)); log.push('mk '+s[0]+','+s[1]); }
  catch(e){ err.push('mk '+String(e).slice(0,70)); }
}
// 删掉穿过射频区的旧竖线
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if(l.net!=='+5V'||l.layer!==2) continue;
  const x1=l.startX/M,x2=l.endX/M,y1=l.startY/M,y2=l.endY/M;
  if(Math.abs(x1-88.6)<0.06 && Math.abs(x2-88.6)<0.06){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del 88.6 竖线 y'+y1.toFixed(1)+'~'+y2.toFixed(1)); }
    catch(e){ err.push('del '+String(e).slice(0,60)); }
  }
}
await new Promise(z=>setTimeout(z,500));
return {log,err,n:(await eda.pcb_PrimitiveLine.getAll()).length};
