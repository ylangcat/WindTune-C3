const M=39.3700787, X=v=>+(v*M).toFixed(4);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const log=[], err=[];
const eq=(a,b)=>Math.abs(a-b)<0.03;

// ---------- 1) 焊盘归位 ----------
const PADS=[
  ['5','SPK_L-', 74.381,25.281,  75.320,27.175],
  ['6','SPK_L+', 77.381,25.281,  77.940,27.175],
  ['7','SPK_R+', 88.880,25.281,  88.331,27.175],
  ['8','SPK_R-', 91.879,25.281,  90.940,27.175],
  ['9','MONO',   74.882,10.279,  75.005, 8.385],
  ['3','GND',    77.381,10.279,  77.605, 8.385],
  ['4','MONO',   79.880,10.279,  80.275, 8.385],
  ['1','+5V',    89.380,10.279,  88.535, 8.385],
  ['2','GND',    91.879,10.279,  91.255, 8.385],
];
let all=await eda.pcb_PrimitivePad.getAll();
for(const [n,net,ox,oy,nx,ny] of PADS){
  const c=all.filter(p=>String(p.padNumber)===n && p.net===net && Math.abs(p.x/M-ox)<0.06 && Math.abs(p.y/M-oy)<0.06);
  if(c.length!==1){ err.push('pad'+n+' match='+c.length); continue; }
  try{ await eda.pcb_PrimitivePad.modify(c[0].primitiveId,{x:X(nx),y:X(ny)}); log.push('pad'+n+' ok'); }
  catch(e){ err.push('pad'+n+' '+String(e).slice(0,60)); }
  await sleep(120);
}

// ---------- 2) 新增走线 ----------
const NEW=[
  ['MONO',1, 75.005, 8.385, 75.005,11.200, 0.25],
  ['MONO',1, 80.275, 8.385, 80.275,11.200, 0.25],
  ['MONO',1, 75.005,11.200, 94.000,11.200, 0.25],
  ['+5V', 1, 80.861, 4.850, 86.000, 4.850, 0.60],
  ['+5V', 1, 86.000, 4.850, 86.000, 8.385, 0.60],
  ['+5V', 1, 86.000, 8.385, 88.535, 8.385, 0.60],
  ['+5V', 1, 88.535, 8.385, 89.481, 9.900, 0.40],
  ['GND', 1, 90.319, 9.900, 91.255, 8.385, 0.40],
];
for(const [net,L,x1,y1,x2,y2,w] of NEW){
  try{ await eda.pcb_PrimitiveLine.create(net,L,X(x1),X(y1),X(x2),X(y2),X(w)); log.push('new '+net); }
  catch(e){ err.push('new '+net+' '+String(e).slice(0,70)); }
  await sleep(140);
}

// ---------- 3) 改/删旧走线 ----------
let lines=await eda.pcb_PrimitiveLine.getAll();
const findL=(net,L,x1,y1,x2,y2)=>lines.find(l=>l.net===net && l.layer===L &&
  eq(l.startX/M,x1)&&eq(l.startY/M,y1)&&eq(l.endX/M,x2)&&eq(l.endY/M,y2));
const MOD=[
  ['GND',1, 76.949,6.096, 76.949,7.450,  76.949,6.096, 76.949,6.950],
  ['GND',1, 76.949,7.450, 63.360,7.450,  76.949,6.950, 63.360,6.950],
  ['SPK_L-',1, 74.381,25.281, 74.381,30.000,  75.320,27.175, 75.320,30.000],
  ['SPK_L-',1, 74.381,30.000, 64.790,30.000,  75.320,30.000, 64.790,30.000],
  ['SPK_L+',2, 77.381,25.281, 77.381,29.000,  77.940,27.175, 77.940,29.000],
  ['SPK_L+',2, 77.381,29.000, 62.290,29.000,  77.940,29.000, 62.290,29.000],
  ['SPK_R+',1, 88.880,25.281, 88.880,31.000,  88.331,27.175, 88.331,31.000],
  ['SPK_R-',1, 91.879,25.281, 94.200,25.281,  90.940,27.175, 94.200,27.175],
];
for(const [net,L,x1,y1,x2,y2,nx1,ny1,nx2,ny2] of MOD){
  const l=findL(net,L,x1,y1,x2,y2);
  if(!l){ err.push('MOD miss '+net+' '+x1+','+y1); continue; }
  try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,{startX:X(nx1),startY:X(ny1),endX:X(nx2),endY:X(ny2)}); log.push('mod '+net); }
  catch(e){ err.push('mod '+net+' '+String(e).slice(0,60)); }
  await sleep(120);
}
const DEL=[
  ['+5V',2, 89.380,7.600, 75.450,7.600],
  ['+5V',2, 75.450,7.600, 75.450,6.100],
  ['+5V',2, 89.380,10.279, 89.380,7.600],
  ['+5V',1, 89.380,10.279, 90.380,10.279],
  ['+5V',1, 90.380,10.279, 90.380,29.030],
  ['+5V',1, 90.400,29.030, 90.840,29.030],
  ['+5V',1, 90.840,29.030, 91.021,29.210],
  ['GND',1, 91.859,29.210, 92.700,29.210],
  ['MONO',1, 79.880,8.600, 77.380,8.600],
  ['MONO',1, 74.882,8.600, 77.380,8.600],
  ['MONO',1, 79.880,8.600, 94.000,8.600],
  ['MONO',1, 79.880,10.279, 79.880,8.600],
  ['MONO',1, 74.882,10.279, 74.882,8.600],
];
for(const [net,L,x1,y1,x2,y2] of DEL){
  const l=findL(net,L,x1,y1,x2,y2);
  if(!l){ err.push('DEL miss '+net+' '+x1+','+y1+'->'+x2+','+y2); continue; }
  try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del '+net); }
  catch(e){ err.push('del '+net+' '+String(e).slice(0,60)); }
  await sleep(120);
}

// ---------- 4) C5 移到模块 +5V 脚旁 ----------
try{
  const comps=await eda.pcb_PrimitiveComponent.getAll();
  const c5=comps.find(c=>c.designator==='C5');
  if(c5){ await eda.pcb_PrimitiveComponent.modify(c5.primitiveId,{x:X(89.900),y:X(9.900)}); log.push('C5 moved'); }
  else err.push('C5 not found');
}catch(e){ err.push('C5 '+String(e).slice(0,80)); }
await sleep(400);

// ---------- 5) 删掉 C5 原来的 GND 过孔 ----------
try{
  const vias=await eda.pcb_PrimitiveVia.getAll();
  for(const v of vias){
    if(v.net==='GND' && Math.abs(v.x/M-92.70)<0.05 && Math.abs(v.y/M-29.21)<0.05){
      await eda.pcb_PrimitiveVia.delete(v.primitiveId); log.push('del via 92.70,29.21');
    }
  }
}catch(e){ err.push('via '+String(e).slice(0,70)); }

await sleep(600);
const P=(await eda.pcb_PrimitivePad.getAll()).filter(p=>p.layer===12 && p.net!=='' && Math.abs(p.x/M-83.1)<12 && Math.abs(p.y/M-17.8)<12);
const c5=  (await eda.pcb_PrimitivePad.getAll()).filter(p=>Math.abs(p.x/M-89.9)<1.2 && Math.abs(p.y/M-9.9)<0.6);
return {log, err,
  pads:P.map(p=>({n:p.padNumber,net:p.net,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)})).sort((a,b)=>a.y-b.y||a.x-b.x),
  c5:c5.map(p=>({n:p.padNumber,net:p.net,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)}))};
