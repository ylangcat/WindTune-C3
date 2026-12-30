const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const all = await eda.sch_PrimitiveComponent.getAll();
const u6 = all.filter(c=>(c.designator||'')==='U6');
const res=[];
for (const c of u6) {
  let pins=[]; try { pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){ pins=[{err:e.message}]; }
  res.push({ id:c.primitiveId, name:c.name, pins: (Array.isArray(pins)?pins:[]).map(p=>({n:p.pinNumber||p.number, name:p.pinName, net:p.net})) });
}
return { total: all.length, u6: res };
