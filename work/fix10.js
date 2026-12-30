const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
// C22 pin1 实际连接点在引脚端点 (605-10, 960)
const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[595,960,565,960], net:'+5V' });
const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:565, y:960, net:'+5V' });
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { ok:[w.ok,l.ok], bad: nets.filter(b=>/^\$/.test(b.trim())).map(b=>b.replace(/\s+/g,' ').trim()), plus5: nets.find(b=>b.includes('+5V')).replace(/\s+/g,' ').trim() };
