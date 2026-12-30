const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if((pid||'').indexOf(c.id)===0) return c.d; } return '?'; };
const pads=[];
for(const p of await eda.pcb_PrimitivePad.getAll()||[]){
  const x=mm(p.x), y=mm(p.y);
  if(x>=68 && x<=99 && y>=5 && y<=33){
    pads.push({id:p.primitiveId,c:dc(p.primitiveId),n:String(p.padNumber),net:p.net||'',
      x,y,L:p.layer,pad:JSON.stringify(p.pad),hole:JSON.stringify(p.specialPad||p.hole||null)});
  }
}
pads.sort((a,b)=>a.y-b.y||a.x-b.x);
const lines=[];
for(const l of await eda.pcb_PrimitiveLine.getAll()||[]){
  const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  if(Math.min(x1,x2)>=68 && Math.max(x1,x2)<=99 && Math.min(y1,y2)>=5 && Math.max(y1,y2)<=33)
    lines.push({net:l.net||'',L:l.layer,x1,y1,x2,y2,w:mm(l.lineWidth),id:l.primitiveId});
}
const vias=[];
for(const v of await eda.pcb_PrimitiveVia.getAll()||[]){
  const x=mm(v.x), y=mm(v.y);
  if(x>=68 && x<=99 && y>=5 && y<=33) vias.push({net:v.net||'',x,y,hole:mm(v.holeDia),dia:mm(v.outerDia)});
}
vias.sort((a,b)=>a.y-b.y||a.x-b.x);
return {pads,lines,vias,comps:own.filter(c=>['U3','R9','R10','C1','C2','U2'].includes(c.d))};
