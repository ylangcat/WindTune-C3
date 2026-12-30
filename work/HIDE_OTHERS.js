const r=await eda.pcb_Layer.setLayerInvisible([1,2,3,5,6,7,8,9,10,11,12,13,14]);
await new Promise(x=>setTimeout(x,300));
const layers=await eda.pcb_Layer.getAllLayers();
return {r, st: layers.filter(l=>[1,2,3,4,5,6,11,12].includes(l.id)).map(l=>({id:l.id,st:l.layerStatus}))};
