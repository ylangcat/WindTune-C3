const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,200));
const all=await eda.pcb_PrimitiveObject.getAll();
return all.map(o=>({id:o.getState_PrimitiveId?o.getState_PrimitiveId():o.primitiveId, L:o.getState_Layer?o.getState_Layer():o.layer,
 x:o.getState_TopLeftX?o.getState_TopLeftX():o.topLeftX, y:o.getState_TopLeftY?o.getState_TopLeftY():o.topLeftY,
 w:o.getState_Width?o.getState_Width():o.width, h:o.getState_Height?o.getState_Height():o.height,
 rot:o.getState_Rotation?o.getState_Rotation():o.rotation, mir:o.getState_Mirror?o.getState_Mirror():o.mirror,
 fn:o.getState_FileName?o.getState_FileName():o.fileName, keys:Object.keys(o)}));
