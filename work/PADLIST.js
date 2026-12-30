const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const out=[];
const comps=await eda.pcb_PrimitiveComponent.getAll();
for(const c of comps){
  try{ const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
    for(const p of pins) out.push({d:c.designator,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer});
  }catch(e){}
}
// free pads
const own=new Set(); for(const c of comps) own.add(c.primitiveId);
const free=(await eda.pcb_PrimitivePad.getAll()).filter(p=>!p.componentId && ![...out].some(o=>false));
const listed=new Set(out.map(o=>o.d+'.'+o.n+'@'+o.x+','+o.y));
for(const p of await eda.pcb_PrimitivePad.getAll()){
  const x=mm(p.x),y=mm(p.y), n=String(p.padNumber);
  const hit=out.some(o=>o.x===x&&o.y===y&&o.n===n);
  if(!hit) out.push({d:(Math.abs(y-34)<0.01&&Math.abs(x-62.291)<2)?'J2':'U3',n,net:p.net||'',x,y,L:p.layer,free:1});
}
return out;
