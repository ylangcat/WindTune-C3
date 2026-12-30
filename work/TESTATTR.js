const U=39.3700787, X=v=>+(v*U).toFixed(4), mm=v=>+(v/U).toFixed(3);
const attr=await eda.pcb_PrimitiveAttribute.getAll();
const da=attr.find(a=>a.primitiveId==='ae04aa0c0def8ea8e2');
const log=[];
try{
  await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:X(90.17),y:X(39.64),fontSize:X(0.70),lineWidth:X(0.10),alignMode:5,rotation:0,mirror:false});
  log.push('modified');
}catch(e){ log.push('ERR '+String(e&&e.message||e).slice(0,200)); }
const a2=await eda.pcb_PrimitiveAttribute.get(da.primitiveId);
log.push({x:mm(a2.x),y:mm(a2.y),fs:mm(a2.fontSize),lw:mm(a2.lineWidth),al:a2.alignMode,rot:a2.rotation,mir:a2.mirror,vv:a2.valueVisible,key:a2.key,val:a2.value});
return log;
