const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const out={vias:[],pads:[],lines:[]};
for(const v of await eda.pcb_PrimitiveVia.getAll()||[]){
  const x=mm(v.x),y=mm(v.y);
  if(x>68&&x<96&&y>18&&y<32) out.vias.push({net:v.net,x,y,hole:mm(v.holeSize||0),dia:mm(v.diameter||0),id:v.primitiveId});
}
for(const p of await eda.pcb_PrimitivePad.getAll()||[]){
  const x=mm(p.x),y=mm(p.y);
  if(x>68&&x<96&&y>18&&y<32) out.pads.push({n:String(p.padNumber),net:p.net||'',x,y,L:p.layer,pad:JSON.stringify(p.pad),id:p.primitiveId});
}
for(const l of await eda.pcb_PrimitiveLine.getAll()||[]){
  const x=mm(l.startX),y=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  if(Math.min(x,x2)>68&&Math.max(x,x2)<96&&Math.min(y,y2)>18&&Math.max(y,y2)<32)
    out.lines.push({net:l.net,L:l.layer,x1:x,y1:y,x2,y2,w:mm(l.width||0)});
}
out.vias.sort((a,b)=>a.x-b.x||a.y-b.y);
out.pads.sort((a,b)=>a.x-b.x||a.y-b.y);
return out;
