const st=await eda.pcb_Layer.setLayerVisible();
await new Promise(r=>setTimeout(r,300));
const layers=await eda.pcb_Layer.getAllLayers();
return {st, layers: layers.filter(l=>[1,2,3,4,5,6,11,12].includes(l.id)).map(l=>({id:l.id,status:l.layerStatus}))};
