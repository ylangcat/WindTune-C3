const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const c=cs.find(x=>x.designator==='C26');
const res={before:c.uniqueId,id:c.primitiveId};
try{ await eda.sch_PrimitiveComponent.modify(c.primitiveId,{uniqueId:'UNIQUEC27'}); res.mod='ok'; }catch(e){ res.modErr=String(e).slice(0,200); }
await new Promise(r=>setTimeout(r,800));
const cs2=await eda.sch_PrimitiveComponent.getAll();
const c2=cs2.find(x=>x.designator==='C26');
res.after=c2?c2.uniqueId:null;
try{ res.sav=JSON.stringify(await eda.sch_Document.save()).slice(0,80); }catch(e){ res.savErr=String(e).slice(0,100); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:(await eda.dmt_Project.getCurrentProjectInfo()).uuid,timeoutMs:20000}).catch(()=>{});
await new Promise(r=>setTimeout(r,1000));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
const g=await eda.sch_SourcePrimitiveComponent.get({projectId:proj.uuid,schematicName:'FM主板原理图_主图',pageName:'P1',designator:'C26'});
res.srcUid=g.value&&g.value.properties['Unique ID'];
return res;
