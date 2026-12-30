const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,800));
const comps = await eda.sch_PrimitiveComponent.getAll();
const out = [];
for (const c of comps) {
  let pins = [];
  try { pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e) { pins = []; }
  out.push({ d:c.designator, part:c.device||c.name||'', pins: pins.map(p=>({n:String(p.pinNumber), nm:p.pinName})) });
}
return out.sort((a,b)=>a.d.localeCompare(b.d));
