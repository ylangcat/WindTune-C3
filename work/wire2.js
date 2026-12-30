const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const comps = await eda.sch_PrimitiveComponent.getAll();
const want = ['R4','R5','R6','C18','C19','C20','C22'];
const pinAt = {};
for (const d of want) {
  const c = comps.find(x=>x.designator===d);
  const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  pinAt[d] = Object.fromEntries(ps.map(p=>[p.pinNumber,{x:p.x,y:p.y}]));
}
const jobs = [
  ['R4','1','+3V3',-1,0], ['R4','2','ENC_A',1,0],
  ['R5','1','+3V3',-1,0], ['R5','2','ENC_B',1,0],
  ['R6','1','+3V3',-1,0], ['R6','2','ENC_SW',1,0],
  ['C18','1','ENC_A',-1,0], ['C18','2','GND',1,0],
  ['C19','1','ENC_B',-1,0], ['C19','2','GND',1,0],
  ['C20','1','ENC_SW',-1,0], ['C20','2','GND',1,0],
  ['C22','1','+5V',-1,0], ['C22','2','GND',1,0]
];
const errs = [];
for (const [d,pin,net,dx,dy] of jobs) {
  const p = pinAt[d][pin]; if(!p){ errs.push({d,pin,err:'no pin'}); continue; }
  const ex = p.x + dx*20, ey = p.y + dy*20;
  const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[p.x,p.y,ex,ey], net });
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:ex, y:ey, net });
  if(!w.ok) errs.push({d,pin,w:w.error}); if(!l.ok) errs.push({d,pin,l:l.error});
}
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
return { pinAt, errs, nets: nets.map(b=>b.replace(/\s+/g,' ').trim()) };
