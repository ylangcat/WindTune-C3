const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = {};
for (const d of ['U2','J3','U7','D2','C23','C24','C1','C2','R3']) {
  const c = comps.find(x=>x.designator===d);
  if (!c) continue;
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out[d] = { x:+(c.x/M).toFixed(2), y:+(c.y/M).toFixed(2), pads: ps.map(p=>({n:String(p.padNumber), net:p.net||'-', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) };
}
return out;
