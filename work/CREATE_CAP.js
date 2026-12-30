const ref={libraryUuid:'23074723ea554aabb43ab1604ec1d120', uuid:'e75b1dc3e8dc517c'};
const res={};
try{
  const c=await eda.pcb_PrimitiveComponent.create(ref,1, 96.0*39.3700787, 53.8*39.3700787, 0, false);
  res.designator=c.designator; res.id=c.primitiveId; res.x=c.x; res.y=c.y; res.rotation=c.rotation;
  res.pads=(c.pads||[]).map(p=>({id:p.primitiveId,n:p.padNumber,x:p.x,y:p.y,net:p.net}));
  res.attrs=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===c.primitiveId).map(a=>({k:a.key,v:a.value,id:a.primitiveId,x:a.x,y:a.y}));
}catch(e){ res.err=String(e)+' '+(e&&e.message||''); }
return res;
