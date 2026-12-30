const M=39.3700787, mm=v=>+(v/M).toFixed(3);
const log=[];
const mod=async(id,prop)=>{ try{ await eda.pcb_PrimitiveAttribute.modify(id,prop); }catch(e){ log.push('ERR attr '+id+' '+String(e)); } };
// ---- C26 existing a065722f83553e4a at (96.0,53.8) rot 0
const id26='a065722f83553e4a';
await eda.pcb_PrimitiveComponent.modify(id26,{designator:'C26'});
let pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id26);
for(const p of pins){
  const net=p.padNumber==='1'?'+5V':'GND';
  await eda.pcb_PrimitivePad.modify(p.primitiveId,{net});
  log.push('C26 pad'+p.padNumber+' '+net+' @'+mm(p.x)+','+mm(p.y)+' id='+p.primitiveId);
}
let at=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id26);
for(const a of at){
  if(a.key==='Designator') await mod(a.primitiveId,{value:'C26',x:95.0*M,y:52.25*M,fontSize:0.7*M,lineWidth:0.1*M,alignMode:5,rotation:0,mirror:false,valueVisible:true,keyVisible:false});
  else if(a.key==='Name') await mod(a.primitiveId,{value:'100nF',x:271.5,y:-475,valueVisible:false,keyVisible:false});
  else await mod(a.primitiveId,{x:271.5,y:-475,valueVisible:false,keyVisible:false});
}
// ---- create C27 at (35.45,69.15) rot 180
const ref={libraryUuid:'23074723ea554aabb43ab1604ec1d120',uuid:'e75b1dc3e8dc517c'};
const c27=await eda.pcb_PrimitiveComponent.create(ref,1,35.45*M,69.15*M,180,false);
const id27=c27.primitiveId;
await eda.pcb_PrimitiveComponent.modify(id27,{designator:'C27'});
let pins27=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id27);
const pp=[];
for(const p of pins27){
  pp.push({n:p.padNumber,x:mm(p.x),y:mm(p.y),id:p.primitiveId});
  const net = mm(p.x)>35.45 ? '+3V3':'GND';
  await eda.pcb_PrimitivePad.modify(p.primitiveId,{net});
  log.push('C27 pad'+p.padNumber+' '+net+' @'+mm(p.x)+','+mm(p.y)+' id='+p.primitiveId);
}
let at27=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id27);
for(const a of at27){
  if(a.key==='Designator') await mod(a.primitiveId,{value:'C27',x:32.4*M,y:68.85*M,fontSize:0.7*M,lineWidth:0.1*M,alignMode:5,rotation:0,mirror:false,valueVisible:true,keyVisible:false});
  else if(a.key==='Name') await mod(a.primitiveId,{value:'100nF',x:271.5,y:-475,valueVisible:false,keyVisible:false});
  else await mod(a.primitiveId,{x:271.5,y:-475,valueVisible:false,keyVisible:false});
}
// readback
let c=await eda.pcb_PrimitiveComponent.get(id26); log.push('read C26 des='+c.designator+' name='+c.name+' rot='+c.rotation);
let c2=await eda.pcb_PrimitiveComponent.get(id27); log.push('read C27 des='+c2.designator+' name='+c2.name+' rot='+c2.rotation+' id='+id27);
const pinsR=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id26);
log.push('C26 nets: '+pinsR.map(p=>p.padNumber+':'+p.net+'@'+mm(p.x)+','+mm(p.y)).join(' | '));
const pinsR2=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id27);
log.push('C27 nets: '+pinsR2.map(p=>p.padNumber+':'+p.net+'@'+mm(p.x)+','+mm(p.y)).join(' | '));
log.push('C26 attrs: '+(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id26).map(a=>a.key+'='+a.value+'@'+mm(a.x)+','+mm(a.y)+' vis='+a.valueVisible).join(' ; '));
log.push('C27 attrs: '+(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id27).map(a=>a.key+'='+a.value+'@'+mm(a.x)+','+mm(a.y)+' vis='+a.valueVisible).join(' ; '));
return {log, id26, id27, pp};
