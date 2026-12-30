const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const c5=comps.find(c=>c.designator==='C5');
const before={id:c5&&c5.primitiveId, x:c5?mm(c5.x):null, y:c5?mm(c5.y):null, rot:c5?c5.rotation:null};
const out={before};
if(c5){
  try{
    await eda.pcb_PrimitiveComponent.modify(c5.primitiveId,{x:89.900*U, y:6.400*U});
    out.move='ok';
  }catch(e){ out.move=String(e&&e.message||e); }
  await new Promise(r=>setTimeout(r,300));
  const c2=await eda.pcb_PrimitiveComponent.get(c5.primitiveId);
  out.after={x:mm(c2.x), y:mm(c2.y), rot:c2.rotation};
  const pads=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf(c5.primitiveId)===0||p.componentId===c5.primitiveId);
  out.pads=pads.map(p=>({n:String(p.padNumber), net:p.net, x:mm(p.x), y:mm(p.y), pad:p.pad}));
}
return out;
