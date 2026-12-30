const id='a065722f83553e4a';
const c=await eda.pcb_PrimitiveComponent.get(id);
const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id);
const at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id);
const mm=v=>+(v/39.3700787).toFixed(3);
return {designator:c.designator,name:c.name, comp:c.component, fp:c.footprint, x:mm(c.x),y:mm(c.y),rot:c.rotation,
  pins:pins.map(p=>({id:p.primitiveId,n:p.padNumber,x:mm(p.x),y:mm(p.y),net:p.net,pad:p.pad,rot:p.rotation})),
  attrs:at.map(a=>({id:a.primitiveId,k:a.key,v:a.value,x:mm(a.x),y:mm(a.y),vis:a.valueVisible,fs:a.fontSize,lw:a.lineWidth,al:a.alignMode,rot:a.rotation,mir:a.mirror,layer:a.layer}))};
