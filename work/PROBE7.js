const out={};
const pl=await eda.pcb_PrimitivePolyline.getAll();
const p=pl.find(q=>q.layer===11);
let proto=p;
const chain=[];
for(let i=0;i<6&&proto;i++){
  const names=Object.getOwnPropertyNames(proto).filter(n=>/setState_Polygon|setState_LineWidth|modify|toSync|done|isAsync/.test(n));
  for(const n of names){ try{ out[i+':'+n]=String(proto[n]).slice(0,900); }catch(e){} }
  proto=Object.getPrototypeOf(proto);
}
try{ out.createPoly=String(eda.pcb_MathPolygon.createPolygon).slice(0,1200); }catch(e){}
try{ out.createComplex=String(eda.pcb_MathPolygon.createComplexPolygon).slice(0,1200); }catch(e){}
out.polyType=typeof p.polygon; out.polyKeys=p.polygon&&Object.keys(p.polygon);
out.isAsync=typeof p.isAsync==='function'?p.isAsync():null;
return out;
