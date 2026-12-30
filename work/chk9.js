await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,1500));
const c=(await eda.pcb_PrimitiveComponent.getAll())||[];
const p=(await eda.pcb_PrimitivePad.getAll())||[];
const l=(await eda.pcb_PrimitiveLine.getAll())||[];
return {comps:c.length,pads:p.length,lines:l.length};