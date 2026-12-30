const log=[];
try{
  const poly = await eda.pcb_MathPolygon.createPolygon([[12,12],[3925,12],[3925,2744],[12,2744]]);
  log.push({poly:!!poly});
  let r=null;
  try{ r = await eda.pcb_PrimitivePour.create('GND', 2, poly); }catch(e1){ log.push({c1:String(e1).slice(0,120)}); }
  if(!r){ try{ r = await eda.pcb_PrimitivePour.create({net:'GND',layer:2,complexPolygon:poly}); }catch(e2){ log.push({c2:String(e2).slice(0,120)}); } }
  log.push({created: r&&r.primitiveId});
}catch(e){ log.push({e:String(e).slice(0,200)}); }
await new Promise(r=>setTimeout(r,1500));
log.push({nPour:(await eda.pcb_PrimitivePour.getAll()).length});
return log;
