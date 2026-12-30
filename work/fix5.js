const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const get = async n => (await eda.lib_Device.search(n)).find(x=>x.name===n);
const r10 = await get('TPM2S103P110R');
const log = [];
const add = await eda.sch_SourcePrimitiveComponent.add({ ...id, libraryUuid: r10.libraryUuid, name: r10.name, x: 440, y: 1230, designator: 'R6', rotation: 0 });
log.push({ R6: add.ok, err: add.ok?null:add.error });
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await new Promise(r=>setTimeout(r,600));
const comps = await eda.sch_PrimitiveComponent.getAll();
const pinAt = {};
for (const d of ['R6','C23','C24']) {
  const c = comps.find(x=>x.designator===d);
  if(!c){ log.push({d,missing:1}); continue; }
  const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  pinAt[d] = Object.fromEntries(ps.map(p=>[p.pinNumber,{x:p.x,y:p.y}]));
}
const jobs = [
  ['R6','1','+3V3',-1,0],['R6','2','ENC_SW',1,0],
  ['C23','1','+5V',-1,0],['C23','2','GND',1,0],
  ['C24','1','+5V',-1,0],['C24','2','GND',1,0]
];
const errs=[];
for (const [d,pin,net,dx,dy] of jobs) {
  const p = (pinAt[d]||{})[pin]; if(!p){ errs.push({d,pin,err:'no pin'}); continue; }
  const ex=p.x+dx*20, ey=p.y+dy*20;
  const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[p.x,p.y,ex,ey], net });
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:ex, y:ey, net });
  if(!w.ok||!l.ok) errs.push({d,pin,n:[w.ok,l.ok]});
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { log, pinAt, errs, nets: nets.map(b=>b.replace(/\s+/g,' ').trim()) };
