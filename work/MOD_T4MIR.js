await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',20000);
const r=await eda.pcb_PrimitiveObject.modify('ae135891bd990594', {mirror:true});
const o=await eda.pcb_PrimitiveObject.get('ae135891bd990594');
return {mir:o&&o.mirror};
