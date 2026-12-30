await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',20000);
await new Promise(r=>setTimeout(r,300));
const all=await eda.pcb_PrimitiveObject.getAll();
const M=39.3700787;
return all.map(o=>({id:o.primitiveId, L:o.layer, x:+(o.topLeftX/M).toFixed(2), ytop:+(o.topLeftY/M).toFixed(2), w:+(o.width/M).toFixed(2), mir:o.mirror, fn:o.fileName}));
