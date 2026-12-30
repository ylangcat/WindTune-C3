const M=39.3700787, X=v=>+(v*M).toFixed(4);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const log=[], err=[];
const PADS=[
  ['5','SPK_L-', 75.320,27.175, 74.381,25.281],
  ['6','SPK_L+', 77.940,27.175, 77.381,25.281],
  ['7','SPK_R+', 88.330,27.175, 88.880,25.281],
  ['8','SPK_R-', 90.940,27.175, 91.879,25.281],
  ['9','MONO',   75.005, 8.385, 74.882,10.279],
  ['3','GND',    77.605, 8.385, 77.381,10.279],
  ['4','MONO',   80.275, 8.385, 79.880,10.279],
  ['1','+5V',    88.535, 8.385, 89.380,10.279],
  ['2','GND',    91.255, 8.385, 91.879,10.279],
];
const all=await eda.pcb_PrimitivePad.getAll();
for(const [n,net,cx,cy,ox,oy] of PADS){
  const c=all.filter(p=>String(p.padNumber)===n && p.net===net && Math.abs(p.x/M-cx)<0.06 && Math.abs(p.y/M-cy)<0.06);
  if(c.length!==1){ err.push('pad'+n+'='+c.length); continue; }
  try{ await eda.pcb_PrimitivePad.modify(c[0].primitiveId,{x:X(ox), y:X(oy)}); log.push('pad'+n+' back'); }
  catch(e){ err.push('pad'+n+' '+String(e).slice(0,60)); }
  await sleep(150);
}
const TR=[['bbcc335d','S',89.380,10.279],['b67c14db','S',89.380,10.279],
          ['a0b20571','S',74.381,25.281],['f94bc280','S',88.880,25.281],
          ['3bc927c1','S',77.381,25.281],['af9ec8ff','S',91.879,25.281],
          ['576003db','S',79.880,10.279],['1ab7e00c','S',74.882,10.279]];
const lines=await eda.pcb_PrimitiveLine.getAll();
for(const [pre,w,nx,ny] of TR){
  const l=lines.find(z=>String(z.primitiveId).startsWith(pre));
  if(!l){ err.push(pre+' missing'); continue; }
  const cur={startX:l.startX,startY:l.startY,endX:l.endX,endY:l.endY};
  cur.startX=X(nx); cur.startY=X(ny);
  try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,cur); }catch(e){ err.push(pre+' '+String(e).slice(0,50)); }
  await sleep(120);
}
await sleep(400);
return {log,err,n:(await eda.pcb_PrimitivePad.getAll()).length};
