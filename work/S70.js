const U=39.3700787, mm=v=>+(v/U).toFixed(4), toMil=v=>+(v*U).toFixed(4);
const CH=[
 ['D_SW',1,6.350,22.901,6.350,23.983,0.25,0.80],
 ['D_SW',1,6.350,23.983,10.296,27.929,0.25,0.80],
 ['D_SW',1,10.296,27.929,10.297,38.090,0.25,0.80],
 ['VBAT_PROT',1,28.568,42.665,29.665,43.761,0.46,0.58],
 ['VBAT_PROT',1,29.665,43.761,29.665,45.742,0.57,0.68],
 ['VBAT_PROT',1,26.842,48.564,26.842,54.047,0.51,0.62],
 ['VSYS',1,16.107,29.117,13.475,31.750,0.47,0.58],
 ['VSYS',2,13.474,31.750,14.550,32.826,0.47,0.58],
 ['VSYS',2,14.550,32.826,15.503,32.826,0.49,0.58],
 ['VSYS',2,15.503,32.826,33.630,14.699,0.57,0.70]
];
const lines=await eda.pcb_PrimitiveLine.getAll();
const near=(a,b)=>Math.abs(a-b)<0.02;
const log=[],err=[];
for(const [net,lay,x1,y1,x2,y2,ow,nw] of CH){
  let hit=null;
  for(const l of lines){
    if((l.net||'')!==net||l.layer!==lay) continue;
    const w=mm(l.lineWidth);
    if(Math.abs(w-ow)>0.02) continue;
    const A=near(mm(l.startX),x1)&&near(mm(l.startY),y1)&&near(mm(l.endX),x2)&&near(mm(l.endY),y2);
    const B=near(mm(l.startX),x2)&&near(mm(l.startY),y2)&&near(mm(l.endX),x1)&&near(mm(l.endY),y1);
    if(A||B){ hit=l; break; }
  }
  if(!hit){ err.push('miss '+net+' ('+x1+','+y1+')->('+x2+','+y2+') w'+ow); continue; }
  try{ await eda.pcb_PrimitiveLine.modify(hit.primitiveId,{lineWidth:toMil(nw)});
       const rr=await eda.pcb_PrimitiveLine.get(hit.primitiveId);
       log.push(net+' '+hit.primitiveId.slice(0,8)+' '+ow+'->'+mm(rr.lineWidth)); }
  catch(e){ err.push(net+': '+String(e&&e.message||e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,100));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
