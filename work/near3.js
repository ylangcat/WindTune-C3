const U = 39.3700787; // mil per mm
const mm = v => +(v/U).toFixed(2);
const X0=78, X1=100, Y0=34, Y1=60;
const inR = (x,y)=> x>=X0&&x<=X1&&y>=Y0&&y<=Y1;
const hits = [];
const lines = await eda.pcb_PrimitiveLine.getAll();
for (const l of lines) {
  const x1=mm(l.startX), y1=mm(l.startY), x2=mm(l.endX), y2=mm(l.endY);
  if (inR(x1,y1)||inR(x2,y2)||inR((x1+x2)/2,(y1+y2)/2))
    hits.push({k:'LINE', id:l.primitiveId, net:l.net, layer:l.layer, w:mm(l.lineWidth), a:[x1,y1], b:[x2,y2]});
}
const vias = await eda.pcb_PrimitiveVia.getAll();
for (const v of vias) { const x=mm(v.x), y=mm(v.y); if (inR(x,y)) hits.push({k:'VIA', id:v.primitiveId, net:v.net, a:[x,y]}); }
const comps = await eda.pcb_PrimitiveComponent.getAll();
for (const c of comps) {
  const cx=mm(c.x), cy=mm(c.y);
  let pins=[]; try { pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){}
  const pj = pins.map(p=>({n:p.number, id:p.primitiveId, x:mm(p.x), y:mm(p.y), net:p.net}));
  const near = pj.some(p=>inR(p.x,p.y));
  if (inR(cx,cy)||near) hits.push({k:'COMP', id:c.primitiveId, des:c.designator, rot:c.rotation, a:[cx,cy], pads:pj});
}
const pl = await eda.pcb_PrimitivePolyline.getAll();
for (const p of pl) {
  const pts = (p.points||[]).map(q=>({x:mm(q.x),y:mm(q.y)}));
  if (!pts.length) continue;
  const xs=pts.map(q=>q.x), ys=pts.map(q=>q.y);
  const bx=[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];
  if (!(bx[2]<X0||bx[0]>X1||bx[3]<Y0||bx[1]>Y1)) hits.push({k:'POLY', id:p.primitiveId, layer:p.layer, net:p.net, bbox:bx, n:pts.length});
}
const pour = await eda.pcb_PrimitivePour.getAll();
return { hits, pours: pour.map(p=>({id:p.primitiveId, net:p.net, layer:p.layer})) };
