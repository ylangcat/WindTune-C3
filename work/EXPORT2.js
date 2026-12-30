const M=39.3700787, mm=v=>+(v/M).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const attr=await eda.pcb_PrimitiveAttribute.getAll();
const compsOut=comps.map(c=>{
  const da=attr.find(a=>a.parentPrimitiveId===c.primitiveId && a.key==='Designator');
  return {id:c.primitiveId,d:c.designator,fp:(c.footprint&&c.footprint.name)||'',x:mm(c.x),y:mm(c.y),L:c.layer,rot:c.rotation||0,
    da: da? {id:da.primitiveId,x:mm(da.x),y:mm(da.y),fs:mm(da.fontSize),lw:mm(da.lineWidth),rot:da.rotation||0,mir:da.mirror?1:0,al:da.alignMode,vv:da.valueVisible}:null};
});
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:mm(s.x),y:mm(s.y),fs:mm(s.fontSize),lw:mm(s.lineWidth),rot:s.rotation||0,mir:s.mirror?1:0,al:s.alignMode}));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({id:l.primitiveId,net:l.net||'',L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:mm(l.lineWidth)}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({id:v.primitiveId,net:v.net||'',x:mm(v.x),y:mm(v.y),d:mm(v.diameter||0)}));
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,rot:p.rotation||0,pad:p.pad}));
const regions=(await eda.pcb_PrimitiveRegion.getAll()).map(r=>({L:r.layer,rule:r.ruleType,poly:r.complexPolygon}));
return {comps:compsOut,strs,lines,vias,pads,regions};
