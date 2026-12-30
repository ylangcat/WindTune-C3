const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const d=await eda.pcb_Drc.checkDetailed({});
const idx={};
for(const p of await eda.pcb_PrimitivePad.getAll()) idx[p.primitiveId]='PAD'+p.padNumber+'['+(p.net||'-')+']';
for(const l of await eda.pcb_PrimitiveLine.getAll()) idx[l.primitiveId]='LINE'+l.net+'/L'+l.layer+'('+mm(l.startX)+','+mm(l.startY)+'-'+mm(l.endX)+','+mm(l.endY)+')';
for(const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId]='VIA'+v.net+'('+mm(v.x)+','+mm(v.y)+')';
for(const r of await eda.pcb_PrimitiveRegion.getAll()) idx[r.primitiveId]='REGION'+(r.net||'')+'/L'+r.layer;
for(const p of await eda.pcb_PrimitivePour.getAll()) idx[p.primitiveId]='POUR'+(p.net||'')+'/L'+p.layer;
return {total:d.totalCount, list:(d.violations||[]).map(x=>({e:x.errorType,r:x.ruleName,x:mm(x.position.x),y:mm(x.position.y),a:idx[x.obj1]||x.obj1Type,b:idx[x.obj2]||x.obj2Type,g:x.clearance||x.minDistance}))};
