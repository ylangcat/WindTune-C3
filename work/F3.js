const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({
  c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',
  x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null,id:p.primitiveId}));
const byComp={};
for(const p of pads){ (byComp[p.c]=byComp[p.c]||[]).push(p.n); }
const compsAll=comps.map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y)})).sort((a,b)=>a.d.localeCompare(b.d,undefined,{numeric:true}));
return {total:pads.length, perComp:Object.fromEntries(Object.entries(byComp).map(([k,v])=>[k,v.length])),
  compsMissingPads: compsAll.filter(c=>!byComp[c.d]).map(c=>c.d),
  U3:pads.filter(p=>p.c==='U3').sort((a,b)=>+a.n-+b.n),
  J3:pads.filter(p=>p.c==='J3').sort((a,b)=>+a.n-+b.n),
  free:pads.filter(p=>p.c==='?')};
