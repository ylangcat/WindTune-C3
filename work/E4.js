const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const X0=56,X1=76,Y0=22,Y1=42;
const lines=(await eda.pcb_PrimitiveLine.getAll()).filter(l=>{
  const x1=l.startX/U,y1=l.startY/U,x2=l.endX/U,y2=l.endY/U;
  return Math.max(x1,x2)>X0&&Math.min(x1,x2)<X1&&Math.max(y1,y2)>Y0&&Math.min(y1,y2)<Y1;
}).map(l=>({n:l.net,L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:mm(l.lineWidth)}));
const pads=(await eda.pcb_PrimitivePad.getAll()).filter(p=>{const x=p.x/U,y=p.y/U;return x>X0&&x<X1&&y>Y0&&y<Y1;})
  .map(p=>({n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,pad:JSON.stringify(p.pad)}));
const strs=(await eda.pcb_PrimitiveString.getAll()).filter(s=>{const x=s.x/U,y=s.y/U;return x>X0&&x<X1&&y>Y0&&y<Y1;})
  .map(s=>({t:s.text,x:mm(s.x),y:mm(s.y),L:s.layer}));
return {lines,pads,strs};
