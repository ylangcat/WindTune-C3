const out={};
const S=async(fn)=>{try{return await fn();}catch(e){return 'ERR '+String(e).slice(0,200);}};
out.arcs=await S(()=>eda.pcb_PrimitiveArc.getAll());
out.polys=await S(()=>eda.pcb_PrimitivePolyline.getAll());
out.fills=await S(()=>eda.pcb_PrimitiveFill.getAll());
out.doc=await S(()=>Object.keys(eda.pcb_Document));
out.board=await S(()=>Object.keys(eda.dmt_Board));
out.pdoc=await S(()=>Object.keys(eda.pcb_Primitive));
return out;
