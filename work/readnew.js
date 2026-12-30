const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const want = ['U7','R3','D2','SW2','R4','R5','R6','R7','R8','C22','C18','C19','C20','C21'];
const comps = await eda.sch_PrimitiveComponent.getAll();
const out = [];
for (const d of want) {
  const c = comps.find(x=>x.designator===d);
  if (!c) { out.push({d, missing:true}); continue; }
  const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out.push({ d, x:c.x, y:c.y, pins: pins.map(p=>({n:p.pinNumber,name:p.pinName,x:p.x,y:p.y})) });
}
return out;
