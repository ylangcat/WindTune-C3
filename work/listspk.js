const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines = await eda.pcb_PrimitiveLine.getAll();
return lines.filter(l=>l.net==='SPK_R+'&&l.layer===1).map(l=>({
  id:l.primitiveId, w:Math.round(l.lineWidth),
  a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)],
  len:+Math.hypot(l.endX-l.startX,l.endY-l.startY).toFixed(2)
}));
