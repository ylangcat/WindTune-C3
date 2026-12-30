const M=39.3700787;
const log=[];
const tries=[
 ()=>eda.pcb_PrimitiveString.create('SMA ANT', 93.5*M, 51.5*M, 3, 0.86*M),
 ()=>eda.pcb_PrimitiveString.create({text:'SMA ANT', x:93.5*M, y:51.5*M, layer:3}),
 ()=>eda.pcb_PrimitiveString.create('SMA ANT', 93.5*M, 51.5*M),
];
for(let i=0;i<tries.length;i++){
  try{ const r=await tries[i](); log.push({i, ok:1, r:r&&r.primitiveId}); break; }
  catch(e){ log.push({i, e:String(e).slice(0,150)}); }
}
await new Promise(r=>setTimeout(r,400));
const st=await eda.pcb_PrimitiveString.getAll();
return {log, n:st.length};
