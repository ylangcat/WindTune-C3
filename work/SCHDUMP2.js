const ws=await eda.sch_PrimitiveWire.getAll();
const at=await eda.sch_PrimitiveAttribute.getAll();
const keys={}; for(const a of at){ keys[a.key]=(keys[a.key]||0)+1; }
return {nW:ws.length, sample:ws.slice(0,5).map(x=>({id:x.primitiveId,line:x.line,net:x.net})),
  u1net:ws.filter(x=>x.net==='SDA'||x.net==='SCL').map(x=>({id:x.primitiveId,line:x.line,net:x.net})),
  keys,
  lab:at.filter(a=>String(a.key).toUpperCase().includes('NET')||String(a.key).toUpperCase().includes('LABEL')).slice(0,30).map(a=>({id:a.primitiveId,key:a.key,val:a.value,x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10}))};
