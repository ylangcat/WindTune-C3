const pcb=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const tr=await eda.pcb_PrimitiveTrack.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const info={comps:pcb.length,pads:pads.length,tr:tr.length,vias:vias.length};
return info;
