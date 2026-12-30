const out=[];
for(const p of await eda.pcb_PrimitivePour.getAll()){
  const o={id:p.primitiveId,L:p.layer,net:p.net,keys:Object.keys(p)};
  out.push(o);
}
// try get pours getters
const log=[];
for(const fn of ['getAllPoured','getAllFilled','getPoured','getFill'])
  { try{ if(eda.pcb_PrimitivePour[fn]) log.push(fn+' exists'); }catch(e){} }
return {out,log};
