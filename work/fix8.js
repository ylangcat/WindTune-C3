const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
const ws = await eda.sch_PrimitiveWire.getAll();
// 找无名线（net 为空）且端点落在目标引脚上的，全部删掉
const targets = [[400,1130],[600,960]];
for (const w of ws) {
  const l = w.line || [];
  if (w.net) continue;
  const pts = [];
  for (let i=0;i<l.length;i+=2) pts.push([l[i],l[i+1]]);
  if (pts.some(([x,y]) => targets.some(([tx,ty]) => Math.abs(x-tx)<0.5 && Math.abs(y-ty)<0.5))) {
    const r = await eda.sch_SourcePrimitiveWire.remove({ ...id, primitiveId: w.primitiveId });
    log.push({ removedWire: w.line, ok: r.ok });
  }
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { log, bad: nets.filter(b=>/^\$/.test(b.trim())).map(b=>b.replace(/\s+/g,' ').trim()) };
