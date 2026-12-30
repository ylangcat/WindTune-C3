await eda.pcb_Layer.setLayerVisible(4, true);
await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',20000);
await eda.dmt_EditorControl.zoomToRegion(60*39.3700787, 86*39.3700787, 28*39.3700787, 8*39.3700787);
await new Promise(r=>setTimeout(r,1500));
const layers=await eda.pcb_Layer.getAllLayers();
return layers.filter(l=>[1,2,3,4].includes(l.id)).map(l=>({id:l.id,status:l.layerStatus}));
