const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const comps=await eda.sch_PrimitiveComponent.getAll();
const out={};
for(const c of comps){
  const pins=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out[c.designator]=pins.map(p=>({n:p.padNumber??p.number, name:p.name||p.pinName||'', net:p.net||''}));
}
return out;
