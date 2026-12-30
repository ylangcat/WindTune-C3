const M=39.3700787, mm=v=>+(v/M).toFixed(3);
const S=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:mm(s.x),y:mm(s.y),fs:+(s.fontSize/M).toFixed(3),rot:s.rotation||0,mir:s.mirror?1:0,rev:s.reverse?1:0,al:s.alignMode}));
const L=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({id:l.primitiveId,net:l.net||'',L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:+(l.lineWidth/M).toFixed(3)}));
const V=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({net:v.net||'',x:mm(v.x),y:mm(v.y),d:+(v.diameter/M).toFixed(3)}));
const P=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,num:p.padNumber,net:p.net||'',x:mm(p.x),y:mm(p.y),rot:p.rotation||0,pad:p.pad}));
const R=(await eda.pcb_PrimitiveRegion.getAll()).map(r=>({L:r.layer,rule:r.ruleType,poly:r.complexPolygon}));
const C=(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),L:c.layer,rot:c.rotation||0}));
return {S,L,V,P,R,C};
