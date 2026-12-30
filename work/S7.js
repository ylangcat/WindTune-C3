const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[], err=[];
const cx=83.13, cy=17.775, W=18.0, H=21.0;
const x1=cx-W/2, x2=cx+W/2, y1=cy-H/2, y2=cy+H/2;
try{
  const poly=await eda.pcb_MathPolygon.createComplexPolygon(
    [X(x1),X(y1),'L',X(x2),X(y1),X(x2),X(y2),X(x1),X(y2),X(x1),X(y1)]);
  const pl=await eda.pcb_PrimitivePolyline.create('',3,poly,X(0.15),false);
  log.push('polyline '+(pl&&pl.getState_PrimitiveId?pl.getState_PrimitiveId():'?'));
}catch(e){ err.push('poly '+String(e).slice(0,140)); }
await new Promise(r=>setTimeout(r,500));
return {log,err};
