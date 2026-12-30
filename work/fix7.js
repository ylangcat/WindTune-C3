const proj = await eda.dmt_Project.getCurrentProjectInfo();
const id = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
const log=[];
// U7-1 /1OE -> GND（向左拉出）
try { const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[400,1130,370,1130], net:'GND' }); const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:370, y:1130, net:'GND' }); log.push({u7oe:[w.ok,l.ok]}); } catch(e){ log.push({u7oe:String(e)}); }
// C22-1 -> +5V（向上拉出）
try { const w = await eda.sch_SourcePrimitiveWire.add({ ...id, line:[600,960,600,930], net:'+5V' }); const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...id, x:600, y:930, net:'+5V' }); log.push({c22:[w.ok,l.ok]}); } catch(e){ log.push({c22:String(e)}); }
await eda.sch_SourceDocument.waitForPersistReady({ projectId: proj.uuid, timeoutMs: 60000 }).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const nets = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim()&&!b.includes('DESIGNATOR')) : [];
const bad = nets.filter(b=>/^\$/.test(b.trim()));
return { log, badNets: bad.map(b=>b.replace(/\s+/g,' ').trim()), nets: nets.map(b=>b.replace(/\s+/g,' ').trim()) };
