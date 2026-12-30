const regs=(await eda.pcb_PrimitiveRegion.getAll())||[];
const pads=(await eda.pcb_PrimitivePad.getAll())||[];
const u3=pads.filter(p=>p.primitiveId&&p.primitiveId.indexOf('bf26f3e942faeb8d')===0).map(p=>({id:p.primitiveId,pad:p.pad}));
const zl=(await eda.pcb_PrimitiveLine.getAll()).filter(l=>l.startX===l.endX&&l.startY===l.endY).map(l=>l.primitiveId);
const d=await eda.pcb_Drc.checkDetailed({});
return {regs:regs.length,u3,zlen:zl.length,drc:d.totalCount,state:d.state};