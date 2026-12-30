const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const X0=60,X1=80,Y0=28,Y1=38;
const lines = await eda.pcb_PrimitiveLine.getAll();
const inR=(x,y)=>x>=X0&&x<=X1&&y>=Y0&&y<=Y1;
const out=[];
for (const l of lines){
  const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  if (inR(x1,y1)||inR(x2,y2)||inR((x1+x2)/2,(y1+y2)/2))
    out.push({n:l.net||'', L:l.layer, w:Math.round(l.lineWidth), a:[x1,y1], b:[x2,y2], id:l.primitiveId});
}
out.sort((p,q)=> (p.a[1]+p.b[1])-(q.a[1]+q.b[1]) );
// J2 焊盘
const j2 = (await eda.pcb_PrimitiveComponent.getAll()).find(c=>c.designator==='J2');
let pads=[]; try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(j2.primitiveId); } catch(e){}
return { lines: out, pads: pads.map(p=>({n:String(p.padNumber), net:p.net, x:mm(p.x), y:mm(p.y)})) };
