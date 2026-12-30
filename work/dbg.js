const lines = await eda.pcb_PrimitiveLine.getAll();
const p5 = lines.filter(l=>l.net==='+5V').map(l=>({
  id:l.primitiveId, L:l.layer, w:l.lineWidth,
  sx:l.startX, sy:l.startY, ex:l.endX, ey:l.endY
}));
p5.sort((a,b)=> Math.hypot(b.ex-b.sx,b.ey-b.sy) - Math.hypot(a.ex-a.sx,a.ey-a.sy));
return { top: p5.slice(0,6), keys: Object.keys(lines[0]||{}) };
