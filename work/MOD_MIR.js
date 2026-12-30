const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const r=await eda.pcb_PrimitiveObject.modify('385cf19102d47bad', {mirror:false});
const o=await eda.pcb_PrimitiveObject.get('385cf19102d47bad');
const sv=await eda.pcb_Document.save();
return {mirror:o&&o.mirror, sv};
