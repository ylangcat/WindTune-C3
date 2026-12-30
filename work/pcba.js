const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1200));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = [];
for (const c of comps) {
  let pads = [];
  try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e) {}
  out.push({
    d:c.designator, x:Math.round(c.x/M*10)/10, y:Math.round(c.y/M*10)/10, rot:c.rotation,
    layer:c.layer, fp:(c.footprint||{}).name||'',
    pads: pads.length,
    padInfo: pads.map(p=>({n:p.padNumber, net:p.net||'', x:Math.round(p.x/M*10)/10, y:Math.round(p.y/M*10)/10}))
  });
}
return out;
