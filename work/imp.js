const r=await eda.pcb_Document.importChanges();
await new Promise(x=>setTimeout(x,2500));
const c=(await eda.pcb_PrimitiveComponent.getAll())||[];
const p=(await eda.pcb_PrimitivePad.getAll())||[];
const l=(await eda.pcb_PrimitiveLine.getAll())||[];
const d=await eda.pcb_Drc.checkDetailed({});
return {r:JSON.stringify(r).slice(0,300), comps:c.length,pads:p.length,lines:l.length,drc:d.totalCount};