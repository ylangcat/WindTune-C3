const U = 39.3700787, mm = v => +(v/U).toFixed(2);
const lines = await eda.pcb_PrimitiveLine.getAll().then(a=>a.filter(l=>l.net==='GND'));
const out = lines.map(l=>({id:l.primitiveId, L:l.layer, w:mm(l.lineWidth),
  a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)]}));
out.sort((p,q)=> (p.a[1]+p.b[1]) - (q.a[1]+q.b[1]));
return out.filter(l=> Math.max(l.a[1],l.b[1])>48 || Math.max(l.a[0],l.b[0])>60);
