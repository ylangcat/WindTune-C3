const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
return comps.map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation,fp:c.footprintUuid||null})).sort((a,b)=>a.d.localeCompare(b.d,undefined,{numeric:true}));
