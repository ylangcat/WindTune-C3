const U=39.3700787,mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const u3=pads.filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0).map(p=>({n:p.padNumber,x:mm(p.x),y:mm(p.y),net:p.net||'',pad:p.pad}));
const comps=(await eda.pcb_PrimitiveComponent.getAll()).filter(c=>c.designator==='U3').map(c=>({x:mm(c.x),y:mm(c.y),rot:c.rotation,fp:c.footprint&&(c.footprint.name||JSON.stringify(c.footprint).slice(0,80))}));
return {u3, comps};