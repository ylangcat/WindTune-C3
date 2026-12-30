const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const near=pads.filter(p=>{const x=p.x/U,y=p.y/U;return x>70&&x<95&&(Math.abs(y-11.07)<1.2||Math.abs(y-24.49)<1.2||Math.abs(y-10.28)<1.2||Math.abs(y-25.28)<1.2);});
return {total:pads.length, near:near.map(p=>({id:p.primitiveId,n:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||'',
  hole:p.hole?JSON.stringify(p.hole):''}))};
