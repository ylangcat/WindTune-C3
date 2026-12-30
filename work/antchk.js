const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines=await eda.pcb_PrimitiveLine.getAll();
const ant=lines.filter(l=>l.net==='ANT').map(l=>({id:l.primitiveId,L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({x:mm(v.x),y:mm(v.y),net:v.net||''}));
const near=vias.filter(v=>v.x>86&&v.y>38&&v.y<55);
const pour=(await eda.pcb_PrimitivePour.getAll())||[];
return {ant, viasNearSMA:near, pourPoly:pour.map(p=>p.complexPolygon&&p.complexPolygon.polygon), nVia:vias.length};
