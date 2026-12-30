const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const comps = await eda.sch_PrimitiveComponent.getAll();
const u1 = comps.find(c=>c.designator==='U1');
const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(u1.primitiveId);
const p3 = pins.find(p=>p.pinName==='GPIO3');
const log = [];
try {
  const w = await eda.sch_PrimitiveWire.create({ line: [p3.x, p3.y, p3.x+40, p3.y], net: 'RGB_DATA' });
  log.push({ step:'wire', id: w && w.primitiveId, hasDone: !!(w && w.done) });
  if (w && w.done) await w.done();
  const l = await eda.sch_PrimitiveAttribute.createNetLabel({ x: p3.x+40, y: p3.y, net: 'RGB_DATA' });
  log.push({ step:'label', id: l && l.primitiveId, hasDone: !!(l && l.done) });
  if (l && l.done) await l.done();
} catch(e) { log.push({ err: String(e) }); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
return { log, hasNet: t.includes('RGB_DATA') };
