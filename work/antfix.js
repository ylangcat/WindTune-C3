const M=39.3700787;
const log=[];
for(const id of ['a1a92df3f844aa53','e9d8691f3504daa2','76d49653d4fb6d2f']){
  try{ await eda.pcb_PrimitiveLine.modify(id,{lineWidth:0.508*M}); log.push({thick:id}); }catch(e){ log.push({e:String(e).slice(0,80),id}); }
}
// 试建过孔
const tries=[
 ()=>eda.pcb_PrimitiveVia.create({x:90.0*M,y:41.0*M,net:'GND',holeDiameter:0.3*M,diameter:0.6*M}),
 ()=>eda.pcb_PrimitiveVia.create(90.0*M,41.0*M,'GND',0.3*M,0.6*M),
];
for(let i=0;i<tries.length;i++){
  try{ const r=await tries[i](); log.push({viaTry:i, ok:1, id:r&&r.primitiveId}); break; }
  catch(e){ log.push({viaTry:i, e:String(e).slice(0,120)}); }
}
await new Promise(r=>setTimeout(r,600));
const vias=await eda.pcb_PrimitiveVia.getAll();
log.push({nVia:vias.length});
return log;
