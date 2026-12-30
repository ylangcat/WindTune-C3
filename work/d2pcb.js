const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1000));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const d2 = comps.find(c=>c.designator==='D2');
const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(d2.primitiveId);
const lines = await eda.pcb_PrimitiveLine.getAll();
const near = lines.filter(l=>{
  const pts=[[l.startX,l.startY],[l.endX,l.endY]];
  return pts.some(([x,y])=>Math.hypot(x-d2.x,y-d2.y) < 12*M);
}).map(l=>({id:l.primitiveId, net:l.net, w:l.lineWidth,
  s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)], e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
const u7 = comps.find(c=>c.designator==='U7');
const u7pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u7.primitiveId);
return {
  d2:{ x:+(d2.x/M).toFixed(2), y:+(d2.y/M).toFixed(2), rot:d2.rotation, layer:d2.layer },
  pads: pads.map(p=>({id:p.primitiveId, n:String(p.padNumber), net:p.net||'', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})),
  near,
  u7p3: u7pads.filter(p=>String(p.padNumber)==='3').map(p=>({net:p.net, x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)}))
};
