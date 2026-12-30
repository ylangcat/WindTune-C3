const out={};
out.fpAPI=Object.keys(eda.lib_Footprint||{});
out.fpProto=Object.getOwnPropertyNames(Object.getPrototypeOf(eda.lib_Footprint||{})).slice(0,40);
try{
  const cs=await eda.pcb_PrimitiveComponent.getAll()||[];
  const u1=cs.find(c=>c.designator==='U1');
  const fp=await eda.lib_Footprint.getByUuid(u1.footprint.uuid,u1.footprint.libraryUuid);
  out.fpKeys=Object.keys(fp||{});
  out.fp=JSON.stringify(fp).slice(0,3000);
}catch(e){ out.err=String(e).slice(0,300); }
return out;
