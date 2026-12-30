const out={};
function list(o){ const s=new Set(); let p=o; let n=0; while(p&&n<6){ for(const k of Object.getOwnPropertyNames(p)) s.add(k); p=Object.getPrototypeOf(p); n++; } return [...s].filter(k=>k!=='constructor'&&!['hasOwnProperty','isPrototypeOf','propertyIsEnumerable','toString','valueOf','toLocaleString'].includes(k)); }
for(const n of ['sch_PrimitiveNetLabel','sch_PrimitiveNetFlag','sch_PrimitiveText','sch_PrimitiveAttribute']){
  try{ out[n]=list(eda[n]); }catch(e){ out[n]='ERR '+String(e).slice(0,60); }
}
// try getPrimitivesInRegion around C25 wire
try{ const r=await eda.sch_Document.getPrimitivesInRegion({x1:1140,y1:590,x2:1240,y2:760}); out.region=JSON.stringify(r).slice(0,1500); }catch(e){ out.regionErr=String(e).slice(0,150); }
try{ const t=await eda.sch_Primitive.getPrimitiveTypeByPrimitiveId('2a7e6fc223c5d776'); out.ptype=t; }catch(e){ out.ptypeErr=String(e).slice(0,100); }
return out;
