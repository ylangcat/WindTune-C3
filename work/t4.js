const U=39.3700787, mm=v=>(v===null||v===undefined)?null:+(v/U).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const out=[];
for(const c of comps){
  let pins=[];
  try{ pins=(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId))||[]; }catch(e){}
  out.push({d:c.designator, x:mm(c.x), y:mm(c.y), rot:+(c.rotation||0), L:c.layer,
    fp:(c.footprint&&c.footprint.name)||'', lib:(c.component&&c.component.uuid&&c.component.uuid.name)||'',
    pins:pins.map(p=>({n:String(p.padNumber), x:mm(p.x), y:mm(p.y), shape:p.pad||null, L:p.layer, net:p.net||''}))});
}
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,shape:p.pad||null,hole:p.hole?JSON.stringify(p.hole):null}));
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text||'',x:mm(s.x),y:mm(s.y),L:s.layer,fs:+(s.fontSize/U).toFixed(3),lw:+(s.lineWidth/U).toFixed(3),al:s.alignMode,rot:+(s.rotation||0)}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({x:mm(v.x),y:mm(v.y),dia:+(mm(v.outerDia)||0.6)}));
return {comps:out,pads,strs,vias};
