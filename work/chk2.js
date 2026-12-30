const U=39.3700787, mm=v=>+(v/U).toFixed(2);
let det=null; try{ det = await eda.pcb_Drc.checkDetailed({}); }catch(e){}
const regs=(await eda.pcb_PrimitiveRegion.getAll()||[]).length;
const pads=(await eda.pcb_PrimitivePad.getAll()||[]).length;
const lines=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
const vias=(await eda.pcb_PrimitiveVia.getAll()||[]).length;
return {drc:det&&det.totalCount, state:det&&det.state, sample:(det&&det.errors||[]).slice(0,5), regs,pads,lines,vias};
