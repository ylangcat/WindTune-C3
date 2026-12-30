const cur=await eda.pcb_Layer.getCurrentLayer();
await eda.pcb_Layer.selectLayer(3);
await new Promise(r=>setTimeout(r,800));
const cur2=await eda.pcb_Layer.getCurrentLayer();
return {cur, cur2};
