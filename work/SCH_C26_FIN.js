const PAGE='e98faaf326b0ff2a';
const proj=await eda.dmt_Project.getCurrentProjectInfo();
let sav='n/a'; try{ sav=JSON.stringify(await eda.sch_Document.save()).slice(0,120); }catch(e){ sav='ERR '+String(e).slice(0,120); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}).catch(()=>{});
await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:30000}).catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const nets=t.split(/\(\r\n/).map(s=>s.replace(/\s+/g,' ').trim()).filter(s=>/C26/.test(s)).map(s=>s.slice(0,250));
return {sav, nets};
