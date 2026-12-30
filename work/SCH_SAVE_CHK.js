const PAGE='e98faaf326b0ff2a', PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
let sav='n/a';
try{ const r=await eda.sch_Document.save(); sav=JSON.stringify(r).slice(0,120); }catch(e){ sav='ERR '+String(e).slice(0,100); }
await eda.sch_SourceDocument.waitForPersistReady({projectId:proj.uuid,timeoutMs:30000}).catch(()=>{});
await new Promise(r=>setTimeout(r,1200));
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
const nets=t.split(/\(\r\n/).map(s=>s.replace(/\s+/g,' ').trim()).filter(s=>/^(SDA|SCL) /.test(s));
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,1500));
return {sav, nets:nets.map(s=>s.slice(0,180))};
