const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
// J1.2 的 GND 线删掉，改接 BAT_NEG
const del = await eda.sch_SourcePrimitiveWire.remove({ ...id, primitiveId: '0da9ab46cfa710e2' });
log.push({ delJ1: del.ok });
const w1 = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[46,775,70,775], net:'BAT_NEG' });
const l1 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:46, y:775, net:'BAT_NEG' });
log.push({ j1:[w1.ok,l1.ok] });
// U5.3 (B-) 已删线，补 BAT_NEG
const w2 = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[135,680,159,680], net:'BAT_NEG' });
const l2 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:159, y:680, net:'BAT_NEG' });
log.push({ u5b:[w2.ok,l2.ok] });
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const start = t.indexOf('(\r\n');
const parts = start>=0 ? t.slice(start).split(/\(\r\n/).filter(s=>s.trim()) : [];
const nets=[];
for (const p of parts) {
  const lines = p.replace(/\)\s*$/,'').trim().split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if (!lines.length) continue;
  const pins = lines.slice(1).map(l=>{const m=l.match(/^([A-Za-z]+\d+)-(\S+)\s+/); return m? m[1]+'.'+m[2]:null;}).filter(Boolean);
  nets.push({name:lines[0], pins});
}
return { log, rel: nets.filter(n=>n.pins.some(p=>p.startsWith('U5.')||p.startsWith('J1.'))) };
