const M=39.3700787, mm=v=>+(v/M).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const out={};
for(const c of comps){
  let ps=c.pads||[];
  out[c.designator]=ps.map(p=>({n:String(p.padNumber??p.n??''),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,shape:p.pad}));
}
return out;
