const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,500));
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log=[];
let comps = await eda.sch_PrimitiveComponent.getAll();
const c22 = comps.find(c=>c.designator==='C22');
if (c22) { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...id, primitiveId: c22.primitiveId, withWires: true }); log.push({removed:r.ok}); }
const it = (await eda.lib_Device.search('100uF 10V 4*7')).find(x=>x.name==='100uF 10V 4*7');
const a = await eda.sch_SourcePrimitiveComponent.add({ ...id, libraryUuid: it.libraryUuid, name: it.name, x: 640, y: 900, designator: 'C22', rotation: 0 });
log.push({added:a.ok});
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await new Promise(r=>setTimeout(r,800));
comps = await eda.sch_PrimitiveComponent.getAll();
const c = comps.find(x=>x.designator==='C22');
const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
const p1 = ps.find(p=>p.pinNumber==='1'), p2 = ps.find(p=>p.pinNumber==='2');
log.push({p1:[p1.x,p1.y,p1.pinLength,p1.rotation], p2:[p2.x,p2.y,p2.pinLength,p2.rotation]});
for (const [p,net,dx] of [[p1,'+5V',-1],[p2,'GND',1]]) {
  const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[p.x,p.y,p.x+dx*25,p.y], net });
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:p.x+dx*25, y:p.y, net });
  log.push({net, ok:w.ok&&l.ok});
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { log, bad: nets.filter(b=>/^\$/.test(b.trim())).map(b=>b.replace(/\s+/g,' ').trim()), plus5hasC22: nets.find(b=>b.includes('+5V')).includes('C22') };
