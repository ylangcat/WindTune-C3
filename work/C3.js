const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId('bf26f3e942faeb8d');
const docs=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0);
const c=(await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator==='U3');
return {
  comp:{x:mm(c.x),y:mm(c.y),r:c.rotation,pads:c.pads.length,padIds:c.pads.map(p=>p.primitiveId).slice(0,3)},
  pins:pins.map(p=>({id:p.primitiveId,x:mm(p.x),y:mm(p.y),net:p.net||''})),
  docPads:docs.map(p=>({id:p.primitiveId,x:mm(p.x),y:mm(p.y),net:p.net||''})),
  totalPads:(await eda.pcb_PrimitivePad.getAll()).length
};
