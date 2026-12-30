const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const pads=await eda.pcb_PrimitivePad.getAll();
const u1=pads.filter(p=>Math.abs(p.x-48.7502*U)<1 && Math.abs(p.y-52.07*U)<1)[0];
const out={id:u1.primitiveId, net:u1.net, keys:Object.keys(u1), pad:u1.pad};
return out;
