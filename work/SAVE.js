await eda.pcb_Document.save();
const regs=await eda.pcb_PrimitiveRegion.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const pours=await eda.pcb_PrimitivePour.getAll();
return {saved:true, regs:regs.length, regLayers:regs.map(r=>r.layer),
  ant:lines.filter(l=>(l.net||'')==='ANT').map(l=>+(l.lineWidth/39.3700787).toFixed(3)),
  pours:pours.length};
