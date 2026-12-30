const M=39.3700787;
const log=[];
const T=[
 ()=>eda.pcb_PrimitiveVia.create('GND', 90*M, 41*M, 0.6*M, 0.3*M),
 ()=>eda.pcb_PrimitiveVia.create(90*M, 41*M, 0.6*M, 0.3*M, 'GND'),
 ()=>eda.pcb_PrimitiveVia.create({net:'GND', x:90*M, y:41*M, hole:0.3*M, pad:0.6*M}),
 ()=>eda.pcb_PrimitiveVia.create({net:'GND', x:90*M, y:41*M, holeWidth:0.3*M, width:0.6*M}),
];
for(let i=0;i<T.length;i++){
  try{ const r=await T[i](); log.push({i, ok:1, id:r&&r.primitiveId}); break; }
  catch(e){ log.push({i, e:String(e).slice(0,130)}); }
}
return {log, n:(await eda.pcb_PrimitiveVia.getAll()).length};
