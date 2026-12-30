const lines = await eda.pcb_PrimitiveLine.getAll();
const p5 = lines.filter(l=>l.net==='+5V').map(l=>({
  id:l.primitiveId, L:l.layer, w:l.lineWidth,
  sx:+(l.startX).toFixed(1), sy:+(l.startY).toFixed(1),
  ex:+(l.endX).toFixed(1), ey:+(l.endY).toFixed(1),
  len:+Math.hypot(l.endX-l.startX,l.endY-l.startY).toFixed(1)
}));
p5.sort((a,b)=> b.len-a.len);
// 板框尺寸参照
const poly = (await eda.pcb_PrimitivePolyline.getAll()).map(p=>({
  L:p.layer, n:(p.points||[]).length,
  x:[Math.min(...(p.points||[]).map(q=>q.x)), Math.max(...(p.points||[]).map(q=>q.x))],
  y:[Math.min(...(p.points||[]).map(q=>q.y)), Math.max(...(p.points||[]).map(q=>q.y))]
}));
const c = (await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator==='U3');
return { n:+p5.length, top:p5.slice(0,8), poly,
  u3:{x:+(c.x).toFixed(1), y:+(c.y).toFixed(1)} };
