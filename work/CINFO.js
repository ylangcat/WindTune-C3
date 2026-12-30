const comps=await eda.pcb_PrimitiveComponent.getAll();
const out=[];
for(const c of comps){
  if(!['D2','R3','J3','C22','C1','U3','C5'].includes(c.designator)) continue;
  const o={}; for(const k of Object.keys(c)){ try{o[k]= (typeof c[k]==='object')?JSON.stringify(c[k]).slice(0,200):String(c[k]).slice(0,120);}catch(e){} }
  out.push(o);
}
return out;
