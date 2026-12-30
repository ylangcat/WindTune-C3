await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,400));
const drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
let s=JSON.stringify(drc); 
return {raw:s.slice(0,2200)};
