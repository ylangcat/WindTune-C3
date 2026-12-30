const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,600));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const out = {};
for (const d of ['U2','SW2','U3','U5','U6','SW1','D2']) {
  const c = comps.find(x=>x.designator===d);
  const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out[d] = pads.map(p=>({n:p.padNumber, net:p.net, x:Math.round(p.x), y:Math.round(p.y)})).sort((a,b)=>String(a.n).localeCompare(String(b.n)));
}
return out;
