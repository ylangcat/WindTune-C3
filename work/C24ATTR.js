const at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId==='30c16a5aa873395c');
return at.map(a=>({id:a.primitiveId,k:a.key,v:a.value,x:a.x,y:a.y,vis:a.valueVisible,kv:a.keyVisible,fs:a.fontSize,lw:a.lineWidth,al:a.alignMode,rot:a.rotation,layer:a.layer}));
