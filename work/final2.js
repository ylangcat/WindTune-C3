try{ await eda.pcb_Document.save(); }catch(e){}
const c=(await eda.pcb_PrimitiveComponent.getAll())||[];
const p=(await eda.pcb_PrimitivePad.getAll())||[];
const l=(await eda.pcb_PrimitiveLine.getAll())||[];
const v=(await eda.pcb_PrimitiveVia.getAll())||[];
const d=await eda.pcb_Drc.checkDetailed({});
return {comps:c.length,pads:p.length,lines:l.length,vias:v.length,drc:d.totalCount};