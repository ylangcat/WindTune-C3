const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines=await eda.pcb_PrimitiveLine.getAll();
const near=lines.filter(l=>{
  const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  const inA=(x,y)=>x>73&&x<90&&y>7&&y<29;
  return inA(x1,y1)||inA(x2,y2)||inA((x1+x2)/2,(y1+y2)/2);
});
return near.map(l=>({id:l.primitiveId,net:l.net||'',L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
