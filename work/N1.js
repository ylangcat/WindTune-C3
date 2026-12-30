const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const keys=comps.length?Object.keys(comps[0]):[];
const cs=comps.map(c=>({
  id:c.primitiveId,d:c.designator,name:c.name||'',val:c.value||c.comment||'',
  fp:c.footprint||c.device||'',x:mm(c.x),y:mm(c.y),rot:c.rotation||0
}));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>{
  const dx=mm(l.endX)-mm(l.startX), dy=mm(l.endY)-mm(l.startY);
  return {id:l.primitiveId,net:l.net||'',L:l.layer,w:mm(l.lineWidth),
    x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),
    len:+Math.hypot(dx,dy).toFixed(2)};
});
const hist={}; lines.forEach(l=>{const k=l.w.toFixed(3); hist[k]=(hist[k]||0)+1;});
const byNet={}; lines.forEach(l=>{ if(!byNet[l.net]) byNet[l.net]={w:{},tot:0,len:0};
  const k=l.w.toFixed(3); byNet[l.net].w[k]=(byNet[l.net].w[k]||0)+l.len; byNet[l.net].tot++; byNet[l.net].len+=l.len;});
return {keys, comps:cs, nLines:lines.length, hist, byNet, lines};
