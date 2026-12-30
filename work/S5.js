const M=39.3700787, X=v=>+(v*M).toFixed(4);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const log=[], err=[];
// 旧 -> 新 （按焊盘编号）
const PADS=[
  ['5','SPK_L-', 74.381,25.281,  75.320,27.175],
  ['6','SPK_L+', 77.381,25.281,  77.940,27.175],
  ['7','SPK_R+', 88.880,25.281,  88.330,27.175],
  ['8','SPK_R-', 91.879,25.281,  90.940,27.175],
  ['9','MONO',   74.882,10.279,  75.005, 8.385],
  ['3','GND',    77.381,10.279,  77.605, 8.385],
  ['4','MONO',   79.880,10.279,  80.275, 8.385],
  ['1','+5V',    89.380,10.279,  88.535, 8.385],
  ['2','GND',    91.879,10.279,  91.255, 8.385],
];
const all=await eda.pcb_PrimitivePad.getAll();
for(const [n,net,ox,oy,nx,ny] of PADS){
  const cand=all.filter(p=>String(p.padNumber)===n && p.net===net && Math.abs(p.x/M-ox)<0.06 && Math.abs(p.y/M-oy)<0.06);
  if(cand.length!==1){ err.push('pad'+n+' 匹配到 '+cand.length+' 个'); continue; }
  try{ await eda.pcb_PrimitivePad.modify(cand[0].primitiveId,{x:X(nx), y:X(ny)});
       log.push('pad'+n+' -> '+nx+','+ny); }
  catch(e){ err.push('pad'+n+' '+String(e).slice(0,80)); }
  await sleep(180);
}
// 走线端点跟随
const TR=[
  ['bbcc335d','S',88.535,8.385], ['b67c14db','S',88.535,8.385],
  ['a0b20571','S',75.320,27.175],['f94bc280','S',88.330,27.175],
  ['3bc927c1','S',77.940,27.175],['af9ec8ff','S',90.940,27.175],
  ['576003db','S',80.275,8.385], ['1ab7e00c','S',75.005,8.385],
];
const lines=await eda.pcb_PrimitiveLine.getAll();
let nT=0;
for(const [pre,which,nx,ny] of TR){
  const l=lines.find(z=>String(z.primitiveId).startsWith(pre));
  if(!l){ err.push('线 '+pre+' 未找到'); continue; }
  const cur={startX:l.startX,startY:l.startY,endX:l.endX,endY:l.endY};
  if(which==='S'){ cur.startX=X(nx); cur.startY=X(ny); } else { cur.endX=X(nx); cur.endY=X(ny); }
  try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,cur); nT++; }
  catch(e){ err.push('线 '+pre+' '+String(e).slice(0,70)); }
  await sleep(150);
}
await sleep(500);
const chk=(await eda.pcb_PrimitivePad.getAll()).filter(p=>p.layer===12 && Math.abs(p.x/M-83.13)<12 && Math.abs(p.y/M-17.8)<12);
return {log, err, nT,
  pads:chk.map(p=>({n:p.padNumber,net:p.net,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)})).sort((a,b)=>a.y-b.y||a.x-b.x)};
