const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,900));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = {};
for (const d of ['U2','SW2','U3']) {
  const c = comps.find(x=>x.designator===d);
  if (!c) { out[d] = 'missing'; continue; }
  let pads = null;
  for (let i=0;i<4;i++){ pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); if (Array.isArray(pads)&&pads.length) break; await new Promise(x=>setTimeout(x,500)); }
  out[d] = (pads||[]).map(p=>({n:p.padNumber, net:p.net||'-', x:Math.round(p.x), y:Math.round(p.y)}));
}
return out;
