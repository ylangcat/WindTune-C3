const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1200));
const proj=await eda.dmt_Project.getCurrentProjectInfo();
let t='';
try{ t=String(await eda.sch_Netlist.getNetlist('Protel2')); }catch(e){ return {err:String(e).slice(0,200)}; }
return {uuid:proj.uuid,len:t.length,netlist:t};
