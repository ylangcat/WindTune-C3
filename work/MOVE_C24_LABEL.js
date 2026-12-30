const M=39.3700787, X=v=>+(v*M).toFixed(4);
const at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId==='30c16a5aa873395c' && a.key==='Designator');
if(!at.length) return {err:'no da'};
await eda.pcb_PrimitiveAttribute.modify(at[0].primitiveId,{x:X(97.0),y:X(55.35)});
await new Promise(r=>setTimeout(r,300));
await eda.pcb_Document.save();
return {ok:true,da:{x:at[0].x/M,y:at[0].y/M,id:at[0].primitiveId}};
