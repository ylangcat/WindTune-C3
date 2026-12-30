const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const PADS=[
  ['1','+5V',   89.380,10.279],
  ['2','GND',   91.879,10.279],
  ['3','MONO',  77.381,10.279],
  ['4','MONO',  79.880,10.279],
  ['6','SPK_L+',77.381,25.281],
  ['7','SPK_R+',88.880,25.281],
  ['8','SPK_R-',91.879,25.281],
];
for(const [n,net,x,y] of PADS){
  try{
    const r=await eda.pcb_PrimitivePad.create(
      12, n, x*M, y*M, 0,
      ['ELLIPSE',66.9,66.9], net,
      ['ROUND',39.37], 0, 0, 0, true, 1
    );
    log.push(n+' '+net+' ok');
  }catch(e){ err.push(n+': '+String(e).slice(0,140)); }
  await sleep(220);
}
await sleep(600);
const all=await eda.pcb_PrimitivePad.getAll()||[];
const U3PTS=[[89.380,10.279],[91.879,10.279],[77.381,10.279],[79.880,10.279],[74.381,25.281],[77.381,25.281],[88.880,25.281],[91.879,25.281]];
const found=[];
for(const [px,py] of U3PTS){
  const m=all.filter(p=>Math.abs(p.x/M-px)<0.02 && Math.abs(p.y/M-py)<0.02);
  found.push({at:[px,py], n:m.map(p=>p.padNumber), net:m.map(p=>p.net), pad:m.map(p=>JSON.stringify(p.pad))});
}
return {log, err, found, total:all.length};
