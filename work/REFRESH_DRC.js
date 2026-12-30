const PAGE='e98faaf326b0ff2a', PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1000));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
let sav='n/a';
try{ sav=JSON.stringify(await eda.sch_Document.save()); }catch(e){ sav='ERR '+String(e).slice(0,100); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}).catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,2500));
const d=await eda.pcb_Drc.checkDetailed({});
const cnt={}; for(const v of (d.violations||[])) cnt[v.errorType]=(cnt[v.errorType]||0)+1;
return {sav, total:d.totalCount, cnt};
