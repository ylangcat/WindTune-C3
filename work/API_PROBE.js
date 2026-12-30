const out={};
function list(o){ const s=new Set(); let p=o; let n=0; while(p&&n<6){ for(const k of Object.getOwnPropertyNames(p)) s.add(k); p=Object.getPrototypeOf(p); n++; } return [...s].filter(k=>k!=='constructor'); }
for(const n of ['sch_SourcePrimitiveAttribute','sch_SourcePrimitiveWire','sch_PrimitiveWire','sch_PrimitiveAttribute','sch_PrimitiveComponent','sch_Netlist','sch_SourceDocument','sch_Document','sch_Primitive']){
  try{ out[n]=list(eda[n]); }catch(e){ out[n]='ERR '+String(e).slice(0,60); }
}
return out;
