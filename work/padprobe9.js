const U=39.3700787;
const all=await eda.pcb_PrimitivePad.getAll();
const keys=Object.keys(all[0]);
const rec=p=>({id:p.primitiveId||'',n:String(p.padNumber),net:p.net||'',L:p.layer,
  x:+(p.x/U).toFixed(3),y:+(p.y/U).toFixed(3),
  pad:p.pad, hole:p.hole, comp:p.componentId||''});
const zero=[],ok=[];
for(const p of all){
  const w=p.pad&&p.pad.width;
  if(p.layer===12 && (!w || w<0.1)) zero.push(rec(p));
  else if(p.layer===12) ok.push(rec(p));
}
return {keys, zeroLayer12:zero.length, zero:zero.slice(0,4), okCount:ok.length, okSample:ok.slice(0,4)};
