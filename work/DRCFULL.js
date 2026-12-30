const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,500));
const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
return {total:r.totalCount, keys:Object.keys(r), first:(r.results||[]).slice(0,12)};
