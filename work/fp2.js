const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const comps = await eda.sch_PrimitiveComponent.getAll();
const out = {};
for (const d of ['U3','U6']) {
  const c = comps.find(x=>x.designator===d);
  const fp = c.footprint || {};
  const r = {};
  try { const s = String(await eda.lib_Footprint.getDocumentSource(fp.uuid, fp.libraryUuid)); r.srcLen = s.length; r.head = s.slice(0,700); } catch(e) { r.srcErr = String(e).slice(0,120); }
  try { const g = await eda.lib_Footprint.getGeometry(fp.uuid, fp.libraryUuid); r.geo = g; } catch(e) { r.geoErr = String(e).slice(0,120); }
  out[d] = r;
}
return out;
