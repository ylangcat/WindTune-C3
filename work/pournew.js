const log=[];
const poly=['R',12,2744,3913,2732,0,0];
const T=[
 ()=>eda.pcb_PrimitivePour.create('GND', 2, {polygon:poly}),
 ()=>eda.pcb_PrimitivePour.create({net:'GND',layer:2,complexPolygon:{polygon:poly}}),
 ()=>eda.pcb_PrimitivePour.create('GND', 2, poly),
];
for(let i=0;i<T.length;i++){
  try{ const r=await T[i](); log.push({i, ok:1, id:r&&r.primitiveId}); break; }
  catch(e){ log.push({i, e:String(e).slice(0,150)}); }
}
await new Promise(r=>setTimeout(r,1500));
return {log, n:(await eda.pcb_PrimitivePour.getAll()).length};
