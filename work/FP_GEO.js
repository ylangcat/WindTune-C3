const out={};
try{
  const fp=await eda.lib_Footprint.get({libraryUuid:'23074723ea554aabb43ab1604ec1d120',uuid:'d2eb143783104550'});
  out.fpKeys=Object.keys(fp||{});
  out.name=fp&&fp.name;
  try{ out.geo=await eda.lib_Footprint.getGeometry(fp); }catch(e){ out.geoErr=String(e).slice(0,120); }
}catch(e){ out.err=String(e).slice(0,200); }
// list all components near U4 from FINAL? just return comps U4
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); const u4=cs.find(c=>c.designator==='U4'); out.u4={model3D:u4.model3D, fp:u4.footprint, x:u4.x, y:u4.y}; }catch(e){ out.u4err=String(e); }
return out;
