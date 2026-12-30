const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const inA=(x,y)=>x>58&&x<92&&y>23&&y<38;
const area=pads.filter(p=>inA(mm(p.x),mm(p.y))).map(p=>({n:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||'',pad:p.pad,hole:p.hole&&p.hole[1]}));
const near=lines.filter(l=>{const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  return (inA(x1,y1)||inA(x2,y2)||inA((x1+x2)/2,(y1+y2)/2));})
  .map(l=>({net:l.net||'',L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
return {pads:area, lines:near};
