const st=await eda.pcb_Layer.setLayerVisible(4, true);
await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',20000);
await eda.dmt_EditorControl.zoomToAllPrimitives();
await new Promise(r=>setTimeout(r,2500));
const layers=await eda.pcb_Layer.getAllLayers();
return {st, s: layers.filter(l=>[1,2,3,4,5,6,11,12].includes(l.id)).map(l=>({id:l.id,st:l.layerStatus}))};
