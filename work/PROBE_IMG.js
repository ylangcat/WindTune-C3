const out={};
out.edaKeys = Object.keys(eda);
out.pcbKeys = Object.keys(eda).filter(k=>k.startsWith('pcb_')||k.startsWith('pcb'));
const res={};
for(const k of out.pcbKeys){
  try{ res[k]=Object.keys(eda[k]||{}); }catch(e){ res[k]='ERR '+String(e).slice(0,80); }
}
out.pcbMethods=res;
return out;
