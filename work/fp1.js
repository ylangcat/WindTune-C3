const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const comps = await eda.sch_PrimitiveComponent.getAll();
const out = {};
for (const d of ['U3','U6','U2','U5','U4','J2']) {
  const c = comps.find(x=>x.designator===d);
  if (!c) { out[d]='missing'; continue; }
  const fp = c.footprint || {};
  let src = '';
  try { src = String(await eda.lib_Footprint.getDocumentSource(fp.uuid, fp.libraryUuid)); } catch(e) { src = 'ERR:'+String(e).slice(0,80); }
  // 抓 pad 定义行
  const lines = src.split(/\r?\n/).filter(l=>/PAD|pad/i.test(l)).slice(0, 14);
  out[d] = { fpName: fp.name, padLines: lines };
}
return out;
