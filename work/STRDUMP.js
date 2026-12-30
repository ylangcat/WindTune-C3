const M=39.3700787, mm=v=>+(v/M).toFixed(4);
const all=await eda.pcb_PrimitiveString.getAll();
return all.map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:mm(s.x),y:mm(s.y),
  fs:+(s.fontSize/M).toFixed(3),lw:+(s.lineWidth/M).toFixed(3),
  al:s.alignMode,rot:s.rotation||0,mir:s.mirror?1:0,rev:s.reverse?1:0,
  keys:Object.keys(s).length}));
