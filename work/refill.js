const log=[];
const pours = await eda.pcb_PrimitivePour.getAll()||[];
log.push({n:pours.length, info:pours.map(p=>({id:p.primitiveId,net:p.net,layer:p.layer,method:p.pourFillMethod,silos:p.preserveSilos,prio:p.pourPriority,lw:p.lineWidth}))});
for(const p of pours){ try{ const r=await eda.pcb_PrimitivePour.rebuildCopperRegion(p.primitiveId); log.push({rebuilt:p.primitiveId, r: r===undefined?'void':r}); }catch(e){ log.push({err:String(e).slice(0,150)}); } }
await new Promise(r=>setTimeout(r,4000));
const det = await eda.pcb_Drc.checkDetailed({});
log.push({drc:det.totalCount, state:det.state, items:(det.violations||[]).map(v=>({r:v.ruleName,e:v.errorType,x:Math.round(v.position.x),y:Math.round(v.position.y),md:v.minDistance,c:v.clearance,o2:v.obj2Type}))});
return log;
