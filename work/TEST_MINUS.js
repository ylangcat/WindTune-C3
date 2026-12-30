const M=39.3700787;
const ids=[];
const tests=[['–',40,1.6],['−',43,1.6],['(-)',46,1.6],['NEG',49,1.6]];
const out=[];
for(const t of tests){
  try{ const r=await eda.pcb_PrimitiveString.create(3,t[1]*M,t[2]*M,t[0],'default',0.7*M,0.13*M,3,0,false,0,false,false); ids.push(r&&r.primitiveId||null); out.push([t[0],r&&r.primitiveId]); }catch(e){ out.push([t[0],'ERR '+String(e).slice(0,50)]); }
}
return {out,ids};
