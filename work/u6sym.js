const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const id = { projectId:'23074723ea554aabb43ab1604ec1d120', schematicName:'FM主板原理图_主图', pageName:'P1' };
const comps = await eda.sch_SourcePrimitiveComponent.getAll(id);
const out = [];
for (const c of comps) {
  if (!/^U6$/.test(c.designator||'')) continue;
  out.push({ des:c.designator, keys:Object.keys(c), pins:c.pins||c.pinList||null, name:c.name });
}
return out;
