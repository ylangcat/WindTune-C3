const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const near=(a,b,t)=>Math.abs(a-b)<t;
const pads=await eda.pcb_PrimitivePad.getAll()||[];
const mid=pads.find(p=>near(p.x/M,77.381,0.03)&&near(p.y/M,10.279,0.03));
if(mid){
  try{
    await eda.pcb_PrimitivePad.modify(mid.primitiveId,{pad:['ELLIPSE',66.9,66.9]});
    log.push('pad3 pad -> ELLIPSE 66.9x66.9');
  }catch(e){ err.push('modifyPad: '+String(e).slice(0,160)); }
}
await sleep(500);
const all=await eda.pcb_PrimitivePad.getAll()||[];
const R1=v=>+v.toFixed(3);
const row=(y0,x0,x1)=>all.filter(p=>near(p.y/M,y0,0.05)&&p.x/M>=x0&&p.x/M<=x1)
  .sort((a,b)=>a.x-b.x)
  .map(p=>({n:p.padNumber,net:p.net,x:R1(p.x/M),y:R1(p.y/M),L:p.layer,pad:JSON.stringify(p.pad),hole:JSON.stringify(p.hole),mt:p.metallization}));
return {log,err,
  input3: row(10.279,70,82),
  power2: row(10.279,85,96),
  spk4:   row(25.281,70,96),
  total: all.length};
