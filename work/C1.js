const log=[];
// A. 修 SMA 禁铜区：只包中心信号脚（94,45）2.54 见方
try{
  const regs=await eda.pcb_PrimitiveRegion.getAll();
  const r=regs[0];
  const cp=await eda.pcb_MathPolygon.createComplexPolygon(['R',3650.8,1721.6,100,100,0,0]);
  await eda.pcb_PrimitiveRegion.modify(r.primitiveId,{complexPolygon:cp});
  log.push({regMoved:r.primitiveId});
}catch(e){ log.push({regErr:String(e).slice(0,120)}); }
await new Promise(r=>setTimeout(r,600));
// B. 铺铜：删掉重建（这次在文档干净状态下）
try{
  for(const p of await eda.pcb_PrimitivePour.getAll()) await eda.pcb_PrimitivePour.delete(p.primitiveId);
  await new Promise(r=>setTimeout(r,800));
  const poly=await eda.pcb_MathPolygon.createComplexPolygon(['R',12,2744,3913,2732,0,0]);
  const np=await eda.pcb_PrimitivePour.create('GND',2,poly);
  log.push({pour:np&&np.primitiveId});
}catch(e){ log.push({pourErr:String(e).slice(0,120)}); }
await new Promise(r=>setTimeout(r,1500));
const regs=await eda.pcb_PrimitiveRegion.getAll();
return {log, regs:regs.map(r=>({id:r.primitiveId,layer:r.layer,rt:JSON.stringify(r.ruleType),poly:r.complexPolygon&&r.complexPolygon.polygon})), nPour:(await eda.pcb_PrimitivePour.getAll()).length};
