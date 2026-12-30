const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const d = await eda.sch_SourcePrimitiveWire.remove({ ...id, primitiveId: 'd4ea3355ef487d69' });
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const start = t.indexOf('(\r\n');
const parts = start>=0 ? t.slice(start).split(/\(\r\n/).filter(s=>s.trim()) : [];
const nets = [];
for (const p of parts) {
  const lines = p.replace(/\)\s*$/,'').trim().split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if (!lines.length) continue;
  const pins = lines.slice(1).map(l=>{const m=l.match(/^([A-Za-z]+\d+)-(\S+)\s+/); return m? m[1]+'.'+m[2]:null;}).filter(Boolean);
  nets.push({name:lines[0], pins});
}
const gnd = nets.find(n=>n.name==='GND');
return { removed: d.ok, gndHasU5_3: gnd ? gnd.pins.includes('U5.3') : null, gndHasU5_4: gnd ? gnd.pins.includes('U5.4') : null, netCount: nets.length };
