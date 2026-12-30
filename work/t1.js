const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({
  d:c.designator, x:mm(c.x), y:mm(c.y), rot:+(c.rotation||0), L:c.layer,
  fp:(c.footprint&&c.footprint.name)||'', lib:(c.component&&c.component.uuid&&c.component.uuid.name)||'',
  pads:(c.pads||[]).map(p=>({n:String(p.padNumber), x:mm(p.x), y:mm(p.y), shape:p.pad||null, L:p.layer, net:p.net||'', hole:p.hole?JSON.stringify(p.hole):null}))
}));
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({id:p.primitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,shape:p.pad||null}));
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({id:s.primitiveId,t:s.text||'',x:mm(s.x),y:mm(s.y),L:s.layer,fs:+(s.fontSize/U).toFixed(3),lw:+(s.lineWidth/U).toFixed(3),al:s.alignMode,rot:+(s.rotation||0)}));
return {comps,pads,strs};
