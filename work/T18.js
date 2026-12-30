const M=39.3700787;
const all=(await eda.pcb_PrimitiveString.getAll())||[];
const hit=all.filter(s=>['C1','C2','C5'].includes(s.text));
return {n:all.length, hit:hit.map(s=>({t:s.text,id:s.primitiveId,L:s.layer,x:+(s.x/M).toFixed(2),y:+(s.y/M).toFixed(2)}))};
