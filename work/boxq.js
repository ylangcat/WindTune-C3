const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const x1=88,x2=100,y1=34,y2=50;
const pads=[], ls=[], cs=[];
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  let minx=1e9,maxx=-1e9,miny=1e9,maxy=-1e9;
  for (const p of ps) { const x=p.x/M,y=p.y/M; minx=Math.min(minx,x);maxx=Math.max(maxx,x);miny=Math.min(miny,y);maxy=Math.max(maxy,y);
    if (x>=x1&&x<=x2&&y>=y1&&y<=y2) pads.push({d:c.designator,n:String(p.padNumber),net:p.net||'-',x:+x.toFixed(2),y:+y.toFixed(2)});
  }
  if (ps.length && maxx>=x1&&minx<=x2&&maxy>=y1&&miny<=y2) cs.push({d:c.designator, box:[+minx.toFixed(1),+miny.toFixed(1),+maxx.toFixed(1),+maxy.toFixed(1)]});
}
for (const l of lines) {
  const s=[l.startX/M,l.startY/M], e=[l.endX/M,l.endY/M];
  if ((s[0]>=x1&&s[0]<=x2&&s[1]>=y1&&s[1]<=y2)||(e[0]>=x1&&e[0]<=x2&&e[1]>=y1&&e[1]<=y2))
    ls.push({net:l.net||'-',L:l.layer,w:l.lineWidth,s:[+s[0].toFixed(2),+s[1].toFixed(2)],e:[+e[0].toFixed(2),+e[1].toFixed(2)]});
}
return { cs, pads, ls };
