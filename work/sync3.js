const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const u6 = comps.find(c=>c.designator==='U6');
const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u6.primitiveId);
return {
  vsys: lines.filter(l=>l.net==='VSYS').map(l=>({L:l.layer,w:l.lineWidth,s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)],e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]})),
  u6: { x:+(u6.x/M).toFixed(2), y:+(u6.y/M).toFixed(2), pads: ps.map(p=>({n:String(p.padNumber), net:p.net||'', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) }
};
