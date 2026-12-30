const out={};
const regs=await eda.pcb_PrimitiveRegion.getAll();
const r=regs[0];
out.n=regs.length;
if(r){
  out.keys=Object.keys(r);
  try{ out.src=r.complexPolygon.getSourceStrictComplex(); }catch(e){ out.srcErr=String(e).slice(0,80); }
  try{ out.center=r.complexPolygon.getCenter(); }catch(e){ out.cErr=String(e).slice(0,80); }
}
return out;
