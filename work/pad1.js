const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const near = pads.filter(p=>{const x=mm(p.x),y=mm(p.y);return x>73&&x<87&&y>8&&y<28;});
const pick = near[0];
const clean = JSON.parse(JSON.stringify(pick,(k,v)=>typeof v==='function'?'[fn]':v));
return {count:near.length, sample:clean, list:near.map(p=>({n:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||'',type:p.padType,pad:p.pad&&JSON.parse(JSON.stringify(p.pad,(k,v)=>typeof v==='function'?'[fn]':v)),hole:p.hole&&JSON.parse(JSON.stringify(p.hole,(k,v)=>typeof v==='function'?'[fn]':v))}))};
