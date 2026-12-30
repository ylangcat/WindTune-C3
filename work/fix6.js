const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log = [];
let comps = await eda.sch_PrimitiveComponent.getAll();
const c23 = comps.find(c=>c.designator==='C23');
if (c23) { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...id, primitiveId: c23.primitiveId, withWires: true }); log.push({c23removed:r.ok}); }
const cn = await (async()=>{const s=await eda.lib_Device.search('CL05B104KO5NNNC'); return s.find(x=>x.name==='CL05B104KO5NNNC');})();
const a = await eda.sch_SourcePrimitiveComponent.add({ ...id, libraryUuid: cn.libraryUuid, name: cn.name, x: 560, y: 860, designator: 'C23', rotation: 0 });
log.push({c23add:a.ok});
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await new Promise(r=>setTimeout(r,500));
comps = await eda.sch_PrimitiveComponent.getAll();
const c = comps.find(x=>x.designator==='C23');
const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
const map = Object.fromEntries(ps.map(p=>[p.pinNumber,{x:p.x,y:p.y}]));
for (const [pin,net,dx] of [['1','+5V',-1],['2','GND',1]]) {
  const p = map[pin];
  const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[p.x,p.y,p.x+dx*20,p.y], net });
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:p.x+dx*20, y:p.y, net });
  log.push({pin,ok:w.ok&&l.ok});
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { log, pins: map, nets: nets.map(b=>b.replace(/\s+/g,' ').trim()) };
