const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,800));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const byLayer = {};
for (const l of lines) byLayer[l.layer] = (byLayer[l.layer]||0)+1;
const res = { byLayer };
// 计算整体范围（所有焊盘）
const comps = await eda.pcb_PrimitiveComponent.getAll();
let minX=1e9,minY=1e9,maxX=-1e9,maxY=-1e9;
const boxes = [];
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  if (!ps.length) continue;
  let a=1e9,b=1e9,cc=-1e9,dd=-1e9;
  for (const p of ps){ a=Math.min(a,p.x); b=Math.min(b,p.y); cc=Math.max(cc,p.x); dd=Math.max(dd,p.y); }
  boxes.push({ d:c.designator, x1:a/M, y1:b/M, x2:cc/M, y2:dd/M });
  minX=Math.min(minX,a); minY=Math.min(minY,b); maxX=Math.max(maxX,cc); maxY=Math.max(maxY,dd);
}
res.extent = { minX:minX/M, minY:minY/M, maxX:maxX/M, maxY:maxY/M };
// 重叠检测（按焊盘包围盒，留 0.3mm 容差）
res.overlaps = [];
for (let i=0;i<boxes.length;i++) for (let j=i+1;j<boxes.length;j++){
  const A=boxes[i], B=boxes[j];
  const ox = Math.min(A.x2,B.x2)-Math.max(A.x1,B.x1);
  const oy = Math.min(A.y2,B.y2)-Math.max(A.y1,B.y1);
  if (ox > 0.3 && oy > 0.3) res.overlaps.push({ a:A.d, b:B.d, ox:+ox.toFixed(2), oy:+oy.toFixed(2) });
}
return res;
