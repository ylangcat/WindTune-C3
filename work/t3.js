const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const out=[];
for(const c of comps.slice(0,3)){
  let pins=null, err=null;
  try{ pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); }
  catch(e){ err=String(e).slice(0,120); }
  out.push({d:c.designator, err, raw:JSON.stringify(pins).slice(0,400)});
}
return out;
