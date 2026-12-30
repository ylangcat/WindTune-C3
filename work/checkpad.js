const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,600));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const M = 39.3700787;
const out = [];
for (const c of comps) {
  const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out.push({ d:c.designator, fp:(c.footprint||{}).name, n:pads.length,
             nets: pads.map(p=>(p.net||'-')).join('|') });
}
return { board: { w: Math.round(100), h: Math.round(70) }, out };
