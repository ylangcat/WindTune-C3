const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const L=(await eda.pcb_PrimitiveLine.getAll()).filter(l=>l.net==='ANT').map(l=>({L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:mm(l.lineWidth)}));
const R=(await eda.pcb_PrimitiveRegion.getAll()).map(r=>({L:r.layer,rule:r.ruleType,poly:r.complexPolygon.polygon}));
const P=(await eda.pcb_PrimitivePad.getAll()).filter(p=>p.net==='ANT').map(p=>({n:p.padNumber,x:mm(p.x),y:mm(p.y),pad:p.pad,layer:p.layer}));
return {L,R,P};
