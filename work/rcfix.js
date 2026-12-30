const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
const d1 = await eda.sch_SourcePrimitiveWire.remove({ ...id, primitiveId: '2a7e6fc223c5d776' });
log.push({ delBulkWire: d1.ok });
const comps = await eda.sch_PrimitiveComponent.getAll();
const r11 = comps.find(c=>c.designator==='R11');
if (r11) { const rr = await eda.sch_SourcePrimitiveComponent.remove({ ...id, primitiveId: r11.primitiveId, withWires: true }); log.push({ delR11: rr.ok }); }
const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[1180,705,1180,665], net:'VSYS' });
const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:1180, y:665, net:'VSYS' });
log.push({ c25:[w.ok,l.ok] });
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
  const pins = lines.slice(1).map(x=>{const m=x.match(/^([A-Za-z]+\d+)-(\S+)\s+/); return m? m[1]+'.'+m[2]:null;}).filter(Boolean);
  nets.push({name:lines[0], pins});
}
return { log, rel: nets.filter(n=>n.name==='VSYS'||n.name.includes('BULK')) };
