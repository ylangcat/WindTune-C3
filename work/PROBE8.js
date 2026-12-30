const out={};
const cases={
 flat:[0,0,'L',0,100,100,100,100,0,0,0],
 objflat:{polygon:[0,0,'L',0,100,100,100,100,0,0,0]},
 arrpts:[[0,0],[0,100],[100,100],[100,0],[0,0]],
 objpts:{polygon:[[0,0],[0,100],[100,100],[100,0],[0,0]]},
 str:'[0,0,"L",0,100,100,100,100,0,0,0]'
};
for(const k in cases){
  try{
    const p=await eda.pcb_MathPolygon.createPolygon(cases[k]);
    if(!p){ out[k]='undefined'; continue; }
    let src=null; try{ src=p.getSource?p.getSource():null; }catch(e){ src='ERR '+String(e).slice(0,80); }
    out[k]={type:typeof p,keys:Object.keys(p),proto:Object.getOwnPropertyNames(Object.getPrototypeOf(p)).slice(0,30),src:JSON.stringify(src).slice(0,200)};
  }catch(e){ out[k]='THROW '+String(e).slice(0,150); }
}
for(const k in cases){
  try{
    const p=eda.pcb_MathPolygon.createComplexPolygon(cases[k]);
    if(!p){ out['C_'+k]='undefined'; continue; }
    let src=null; try{ src=p.getSource?p.getSource():null; }catch(e){ src='ERR '+String(e).slice(0,80); }
    out['C_'+k]={type:typeof p,keys:Object.keys(p),proto:Object.getOwnPropertyNames(Object.getPrototypeOf(p)).slice(0,30),src:JSON.stringify(src).slice(0,200)};
  }catch(e){ out['C_'+k]='THROW '+String(e).slice(0,150); }
}
return out;
