const SCH='278228c6759dabb5', PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,2500));
const r=await eda.pcb_Document.importChanges();
await new Promise(x=>setTimeout(x,3000));
await eda.pcb_Document.save();
const d=await eda.pcb_Drc.checkDetailed({});
return {imp:String(r),drc:d.totalCount,state:d.state};