const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
const id={projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1'};
const log=[],err=[];
for(const pid of ['20c8309a080ef01d','e4b943e2bd136c47']){
  try{ const r=await eda.sch_SourcePrimitiveWire.remove({...id,primitiveId:pid}); log.push('del '+pid.slice(0,8)+' ok='+r.ok); }
  catch(e){ err.push('del '+pid+' '+String(e).slice(0,80)); }
  await new Promise(r=>setTimeout(r,250));
}
for(const [x,y,net] of [[445,695,'SDA'],[445,665,'SCL']]){
  try{ const w=await eda.sch_SourcePrimitiveWire.add({...id,line:[421,y,x,y],net}); log.push('wire '+net+' ok='+w.ok);
       const l=await eda.sch_SourcePrimitiveAttribute.addNetLabel({...id,x:421,y:y,net}); log.push('label '+net+' ok='+l.ok); }
  catch(e){ err.push('add '+net+' '+String(e).slice(0,80)); }
  await new Promise(r=>setTimeout(r,250));
}
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:60000}).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}).catch(()=>{});
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const nets=t.split(/\(\r\n/).map(s=>s.replace(/\s+/g,' ').trim()).filter(s=>/^(SDA|SCL) /.test(s));
return {log,err,nets:nets.map(s=>s.slice(0,400))};
