const log=[];
const poly=["R",12,2744,3913,2732,0,0];
const T=[
 ['positional', ()=>eda.pcb_PrimitivePour.create('GND', 2, poly)],
 ['object',     ()=>eda.pcb_PrimitivePour.create({net:'GND', layer:2, complexPolygon:{polygon:poly}})],
 ['array-of-obj',()=>eda.pcb_PrimitivePour.create({net:'GND', layer:2, complexPolygon:poly})],
];
for(const [name,fn] of T){
  try{ const r=await fn(); log.push({name, ok:1, id:r&&r.primitiveId, r:String(JSON.stringify(r)).slice(0,120)}); break; }
  catch(e){ log.push({name, e:String(e).slice(0,140)}); }
}
await new Promise(r=>setTimeout(r,1500));
const pours=await eda.pcb_PrimitivePour.getAll();
return {log, n:pours.length, p:pours.map(x=>({id:x.primitiveId,net:x.net,layer:x.layer,poly:x.complexPolygon&&x.complexPolygon.polygon}))};
