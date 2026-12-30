const M=39.3700787;
const log=[];
try{ const r=await eda.pcb_PrimitiveVia.create('GND', 20*M, 60*M, 0.4*M, 0.8*M);
  log.push('created '+JSON.stringify({keys:Object.keys(r).slice(0,20)}));
  const v=await eda.pcb_PrimitiveVia.get(r.getState_PrimitiveId?r.getState_PrimitiveId():r.primitiveId);
  log.push({x:v.x,y:v.y,dia:v.diameter,drill:v.drill,hole:v.hole});
  await eda.pcb_PrimitiveVia.delete(r.getState_PrimitiveId?r.getState_PrimitiveId():r.primitiveId);
  log.push('deleted');
}catch(e){ log.push('ERR '+String(e&&e.message||e).slice(0,200)); }
return log;
