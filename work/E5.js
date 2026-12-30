const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y)})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({
  id:p.primitiveId,c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',
  x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null}));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({
  id:l.primitiveId,net:l.net||'',L:l.layer,w:mm(l.lineWidth),
  x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY)}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({
  id:v.primitiveId,net:v.net||'',x:mm(v.x),y:mm(v.y),hole:mm(v.holeDia),dia:mm(v.outerDia)}));
const regs=(await eda.pcb_PrimitiveRegion.getAll()).map(z=>({
  id:z.primitiveId,L:z.layer,rt:z.ruleType,net:z.net||'',
  poly:(z.complexPolygon&&z.complexPolygon.polygon)||null}));
const pours=(await eda.pcb_PrimitivePour.getAll()).map(p=>({id:p.primitiveId,net:p.net||'',L:p.layer}));
return {pads,lines,vias,regs,pours};
