const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const d=await eda.pcb_Drc.checkDetailed({includeGroups:false});
const out={keys:Object.keys(d||{})};
try{ out.n=Array.isArray(d)?d.length:null; }catch(e){}
out.text=JSON.stringify(d).slice(0,1200);
return out;
