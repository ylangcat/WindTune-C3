const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
for (const pid of ['4c1b1517a86460fb','ed421964494b6c64']) {
  try {
    const r = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...id, primitiveId: pid });
    log.push({ pid, ok: r.ok, err: r.ok?null:r.error });
  } catch(e) { log.push({ pid, err: String(e) }); }
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { log, nets: nets.filter(b=>/C22|U7-1 /.test(b)).map(b=>b.replace(/\s+/g,' ').trim()) };
