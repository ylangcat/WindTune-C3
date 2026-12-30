const M=39.3700787, mm=v=>Math.round(v/M*1000)/1000;
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own={}; for(const c of comps) own[c.primitiveId]=c.designator;
const a=await eda.pcb_PrimitiveAttribute.getAll();
return a.map(x=>({c:own[x.parentPrimitiveId]||('?'+String(x.parentPrimitiveId).slice(0,6)),key:x.key,val:x.value,kv:x.keyVisible,vv:x.valueVisible,l:x.layer,x:mm(x.x),y:mm(x.y),fs:Math.round(x.fontSize/M*100)/100,rot:Math.round(x.rotation||0),mir:x.mirror?1:0}));
