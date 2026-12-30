const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return '?'; };
return (await eda.pcb_PrimitivePad.getAll()).map(p=>({
  id:p.primitiveId,c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',
  x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null}));
