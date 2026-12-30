const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const log=[];
for(const [x1,x2,net,lx] of [[1006,1030,'+3V3',1018],[1070,1094,'GND',1082]]){
  const w=await eda.sch_SourcePrimitiveWire.add({...id,line:[x1,960,x2,960],net});
  log.push({add:net,w});
  const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({...id,x:lx,y:960,net});
  log.push({lbl:net,l});
  await new Promise(r=>setTimeout(r,300));
}
await new Promise(r=>setTimeout(r,1500));
let sav='n/a';
try{ sav=JSON.stringify(await eda.sch_Document.save()).slice(0,120); }catch(e){ sav='ERR '+String(e).slice(0,100); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}).catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const all=t.split(/\(\r\n/).map(s=>s.replace(/\s+/g,' ').trim());
const nets=all.filter(s=>/C26/.test(s)).map(s=>s.slice(0,300));
const v=await eda.sch_SourcePrimitiveWire.getAll({...id}).catch(e=>'ERR '+String(e).slice(0,100));
return {log:log.map(x=>JSON.stringify(x).slice(0,180)), sav, nets};
