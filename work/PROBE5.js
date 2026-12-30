const out={};
const g=o=>{try{return Object.getOwnPropertyNames(Object.getPrototypeOf(o));}catch(e){return String(e);}};
out.polyClass=g(eda.pcb_PrimitivePolyline);
out.lineClass=g(eda.pcb_PrimitiveLine);
out.arcClass=g(eda.pcb_PrimitiveArc);
out.mathPoly=g(eda.pcb_MathPolygon);
out.lineGetAllSig=String(eda.pcb_PrimitiveLine.create).slice(0,400);
out.arcGetAllSig=String(eda.pcb_PrimitiveArc.create).slice(0,700);
try{ const pl=await eda.pcb_PrimitivePolyline.getAll(); out.inst=g(pl[0]); out.instKeys=Object.keys(pl[0]); }catch(e){ out.e=String(e); }
return out;
