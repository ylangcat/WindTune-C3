const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = {};
for (const d of ['J1','U5','C25','R11','C6','D1','SW1']) {
  const c = comps.find(x=>x.designator===d);
  if (!c) { out[d]='missing'; continue; }
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out[d] = { id:c.primitiveId, x:+(c.x/M).toFixed(2), y:+(c.y/M).toFixed(2), rot:c.rotation,
             pads: ps.map(p=>({id:p.primitiveId, n:String(p.padNumber), net:p.net||'', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) };
}
const lines = await eda.pcb_PrimitiveLine.getAll();
out.traces = lines.filter(l=>['GND','VSYS_BULK','VBAT','BAT_NEG'].includes(l.net||''))
  .filter(l=>{
    const pts=[[l.startX,l.startY],[l.endX,l.endY]];
    return pts.some(([x,y])=> (x/M<30 && y/M>25 && y/M<55));
  })
  .map(l=>({id:l.primitiveId, net:l.net, layer:l.layer, w:l.lineWidth,
            s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)], e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
return out;
