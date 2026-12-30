const M=39.3700787, mm=v=>+(v/M).toFixed(3);
const strs=await eda.pcb_PrimitiveString.getAll();
return strs.map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:mm(s.x),y:mm(s.y),fs:mm(s.fontSize),lw:mm(s.lineWidth),rot:s.rotation||0,mir:s.mirror?1:0}));
