const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const U = 39.3700787, mm = v => +(v/U).toFixed(2);
const out = {};
const all = await eda.sch_PrimitiveComponent.getAll();
for (const des of ['U6']) {
  const c = all.find(x=>(x.designator||'')===des);
  if (!c) continue;
  let pins=[]; try { pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){}
  out[des] = { name:c.name, fp:c.footprint && c.footprint.name,
    pins:(pins||[]).map(p=>({n:p.pinNumber, name:p.pinName, nc:p.noConnected})) };
}
return out;
