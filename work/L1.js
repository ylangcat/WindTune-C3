const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const all=await eda.pcb_PrimitivePad.getAll()||[];
const t=all.filter(p=>Math.abs(p.x/U-77.381)<0.02 && Math.abs(p.y/U-10.279)<0.02)[0];
const t9=all.filter(p=>Math.abs(p.x/U-74.419)<0.05 && Math.abs(p.y/U-10.160)<0.05)[0];
function dump(o){
  if(!o) return null;
  const r={};
  for(const k of Object.keys(o)){
    const v=o[k];
    if(v===null||v===undefined||typeof v==='function') continue;
    if(typeof v==='object'){ try{r[k]=JSON.stringify(v).slice(0,120);}catch(e){r[k]='[obj]';} }
    else r[k]=v;
  }
  return r;
}
return {pad3:dump(t), pad9:dump(t9),
  keys:t?Object.keys(t):null, keys9:t9?Object.keys(t9):null};
