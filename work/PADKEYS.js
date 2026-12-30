const pads=await eda.pcb_PrimitivePad.getAll();
return [Object.keys(pads[0]), {p:pads[0].padNumber,parent:pads[0].parentPrimitiveId, comp:pads[0].componentId, x:pads[0].x, y:pads[0].y}];
