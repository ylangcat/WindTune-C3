const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
const comps = await eda.sch_PrimitiveComponent.getAll();

// 1) 删除 D1（串联肖特基，压降 0.35V / 0.4W 发热，冗余）
for (const des of ['D1','SW1']) {
  const c = comps.find(x=>x.designator===des);
  if (!c) { log.push({des, skip:'not found'}); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.remove({ ...id, primitiveId: c.primitiveId, withWires: true });
  log.push({ des, removed: r.ok, err: r.ok?null:r.error });
}
// 2) 换 SS12D00G3 拨动开关
const ss = (await eda.lib_Device.search('SS12D00G3_C50377147'))[0];
const add = await eda.sch_SourcePrimitiveComponent.add({ ...id, libraryUuid: ss.libraryUuid, name: ss.name, x: 300, y: 470, designator: 'SW1', rotation: 0 });
log.push({ addSwitch: add.ok, err: add.ok?null:add.error });
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
const pins = add.ok ? await eda.sch_SourcePin.getGeometry({ ...id, designator: 'SW1' }).catch(e=>String(e)) : null;
return { log, swPins: pins };
