const p=(await eda.pcb_PrimitivePour.getAll())||[];
const pd=(await eda.pcb_PrimitivePoured.getAll())||[];
const regs=(await eda.pcb_PrimitiveRegion.getAll())||[];
return {pours:p.map(x=>({id:x.primitiveId,net:x.net,layer:x.layer,poly:x.complexPolygon&&x.complexPolygon.polygon})), poured:pd.length, pouredIds:pd.map(x=>x.primitiveId), regs:regs.length};