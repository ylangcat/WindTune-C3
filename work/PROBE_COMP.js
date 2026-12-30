const out={};
function list(o){ const s=new Set(); let p=o; let n=0; while(p&&n<6){ for(const k of Object.getOwnPropertyNames(p)) s.add(k); p=Object.getPrototypeOf(p); n++; } return [...s].filter(k=>k!=='constructor'&&!['hasOwnProperty','isPrototypeOf','propertyIsEnumerable','toString','valueOf','toLocaleString'].includes(k)); }
for(const n of ['pcb_PrimitiveComponent','pcb_PrimitivePad','pcb_PrimitiveAttribute','lib_Footprint','lib_Device','lib_PrimitiveComponent','pcb_Primitive','pcb_Document']){
  try{ out[n]=list(eda[n]); }catch(e){ out[n]='ERR '+String(e).slice(0,80); }
}
// existing comp sample fields
const cs=await eda.pcb_PrimitiveComponent.getAll();
out.comp0 = cs.filter(c=>c.designator==='C24'||c.designator==='C3'||c.designator==='D2'||c.designator==='U4').map(c=>{const o={}; for(const k of Object.keys(c)) o[k]=typeof c[k]==='object'?JSON.stringify(c[k]).slice(0,120):c[k]; return o;});
return out;
