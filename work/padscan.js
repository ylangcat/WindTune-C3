const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const bad=[], kinds={};
for(const p of pads){
  const s=Array.isArray(p.pad)?p.pad[0]:'?';
  kinds[s]=(kinds[s]||0)+1;
  const w = Array.isArray(p.pad)? p.pad[1] : 0;
  const h = Array.isArray(p.pad)? p.pad[2] : 0;
  if (typeof w==='number' && w<1) bad.push({id:p.primitiveId,net:p.net||'',x:mm(p.x),y:mm(p.y),pad:p.pad});
}
return {total:pads.length, kinds, badCount:bad.length, bad:bad.slice(0,40)};
