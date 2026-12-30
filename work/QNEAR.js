const M=39.3700787, mm=v=>+(v/M).toFixed(3);
const vias=(await eda.pcb_PrimitiveVia.getAll()).filter(v=>{const x=v.x/M,y=v.y/M; return x>40&&x<44&&y>36&&y<39.5;}).map(v=>({x:mm(v.x),y:mm(v.y),net:v.net,d:mm(v.diameter),drill:mm(v.drill),id:v.primitiveId}));
const pads=(await eda.pcb_PrimitivePad.getAll()).filter(p=>{const x=p.x/M,y=p.y/M; return x>40&&x<44&&y>36&&y<39.5;}).map(p=>({x:mm(p.x),y:mm(p.y),net:p.net,n:p.padNumber,L:p.layer}));
const strs=(await eda.pcb_PrimitiveString.getAll()).filter(p=>{const x=p.x/M,y=p.y/M; return x>40&&x<44&&y>36&&y<39.5;}).map(p=>({t:p.text,x:mm(p.x),y:mm(p.y),L:p.layer}));
return {vias,pads,strs};
