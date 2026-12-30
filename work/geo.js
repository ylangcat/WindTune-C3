const U = 39.3700787, mm = v => +((v||0)/U).toFixed(2);
const comps = [];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  let pads=[]; try { const p=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); if(Array.isArray(p)) pads=p; } catch(e){}
  comps.push({ d:c.designator, x:mm(c.x), y:mm(c.y), r:c.rotation, n:pads.length,
    p: pads.map(q=>({n:String(q.padNumber), x:mm(q.x), y:mm(q.y), net:q.net||''})) });
}
const lines = (await eda.pcb_PrimitiveLine.getAll()).map(l=>({n:l.net||'', L:l.layer,
  x1:mm(l.startX), y1:mm(l.startY), x2:mm(l.endX), y2:mm(l.endY), w:mm(l.lineWidth)}));
const vias = (await eda.pcb_PrimitiveVia.getAll()).map(v=>({x:mm(v.x), y:mm(v.y), n:v.net||''}));
const polys = (await eda.pcb_PrimitivePolyline.getAll()).map(p=>({
  L:p.layer, net:p.net||'', pts:(p.points||[]).map(q=>({x:mm(q.x), y:mm(q.y)}))}));
const holes = polys.filter(p=>p.pts.length===2); // 板框矩形可能是2点
return { comps, lines, vias, polys: polys.map(p=>({L:p.L, n:p.pts.length, bbox: p.pts.length?[Math.min(...p.pts.map(q=>q.x)),Math.min(...p.pts.map(q=>q.y)),Math.max(...p.pts.map(q=>q.x)),Math.max(...p.pts.map(q=>q.y))]:null})) };
