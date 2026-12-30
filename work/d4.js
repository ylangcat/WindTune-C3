const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const d=await eda.pcb_Drc.checkDetailed({});
const lines=await eda.pcb_PrimitiveLine.getAll();
const inA=(x,y)=>x>58&&x<100&&y>4&&y<40;
const L=lines.filter(l=>{const a=[l.startX/U,l.startY/U],b=[l.endX/U,l.endY/U];
  return (inA(a[0],a[1])||inA(b[0],b[1])||inA((a[0]+b[0])/2,(a[1]+b[1])/2));})
 .map(l=>({id:l.primitiveId,net:l.net||'',L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).filter(v=>inA(v.x/U,v.y/U)).map(v=>({id:v.primitiveId,x:mm(v.x),y:mm(v.y),net:v.net||''}));
return {drc:d.totalCount, items:(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type,x:mm(x.position.x),y:mm(x.position.y),md:x.minDistance,c:x.clearance})), L, vias};
