const PAGE='e98faaf326b0ff2a';
const proj=await eda.dmt_Project.getCurrentProjectInfo();
const info={proj};
try{ info.docs=await eda.dmt_EditorControl.getAllDocumentInfos?await eda.dmt_EditorControl.getAllDocumentInfos():'no fn'; }catch(e){ info.docsErr=String(e).slice(0,120); }
let sav='n/a';
try{ sav=JSON.stringify(await eda.sch_Document.save()).slice(0,120); }catch(e){ sav='ERR '+String(e).slice(0,120); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}).catch(()=>{});
await new Promise(r=>setTimeout(r,2500));
let t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const has=t.includes('C26');
info.sav=sav; info.has=has; info.len=t.length;
return info;
