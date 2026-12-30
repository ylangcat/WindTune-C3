const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
// 模块外框 18.0 x 21.0，中心 (83.13,17.78)
const cx=83.13, cy=17.775, W=18.0, H=21.0;
const x1=cx-W/2, x2=cx+W/2, y1=cy-H/2, y2=cy+H/2;
const EDG=[[x1,y1,x2,y1],[x2,y1,x2,y2],[x2,y2,x1,y2],[x1,y2,x1,y1]];
for(const [a,b,c,d] of EDG){
  try{ await eda.pcb_PrimitiveLine.create('',3,X(a),X(b),X(c),X(d),X(0.15)); log.push('edge'); }
  catch(e){ err.push(String(e).slice(0,90)); }
  await new Promise(r=>setTimeout(r,150));
}
// 文字标注
try{
  await eda.pcb_PrimitiveString.create(3, X(cx), X(y2-1.1), 'PAM8403 18x21', 'default', X(0.8), X(0.12), 5, 0, false, 0, false, false);
  log.push('text');
}catch(e){ err.push('text '+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,400));
return {log,err,box:[x1,y1,x2,y2]};
