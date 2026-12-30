const U=39.3700787, M=v=>v*U, mm=v=>+(v/U).toFixed(2);
const lines = await eda.pcb_PrimitiveLine.getAll();
const cand = lines.filter(l=>l.net==='SPK_R+' && l.layer===1).map(l=>({
  id:l.primitiveId, w:Math.round(l.lineWidth),
  a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)]
}));
// 找水平段 y≈32.57、竖直段、斜段
const horiz = cand.find(c=>Math.abs(c.a[1]-c.b[1])<0.2 && c.a[1]>32 && c.a[1]<33.2);
const vert  = cand.find(c=>Math.abs(c.a[0]-c.b[0])<0.2 && Math.abs(c.a[0]-67.29)<0.3 && Math.max(c.a[1],c.b[1])>34.5);
const diag  = cand.find(c=>Math.abs(c.b[0]-81.28)<0.2 && Math.abs(c.b[1]-24.49)<0.2);
const kink  = cand.find(c=>Math.abs(c.a[0]-67.29)<0.3 && Math.abs(c.a[1]-32.66)<0.3);
return { cand, horiz, vert, diag, kink };
