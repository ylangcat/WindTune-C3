const M=39.3700787, X=v=>v*M;
const out={};
const before=(await eda.pcb_PrimitiveRegion.getAll()).length;
let cp=null, err=null;
try{ cp=await eda.pcb_MathPolygon.createComplexPolygon(['P', X(20),X(20), X(24),X(20), X(24),X(24), X(20),X(24)]); out.cp=JSON.stringify(cp).slice(0,200); }
catch(e){ err='P: '+String(e).slice(0,120); }
if(cp){
  try{ const r=await eda.pcb_PrimitiveRegion.create(2, cp, [6,7], 'TEST_POLY', 10, false); out.created=String(r).slice(0,80); }
  catch(e){ err=(err||'')+' | create: '+String(e).slice(0,120); }
}
await new Promise(z=>setTimeout(z,600));
const regs=await eda.pcb_PrimitiveRegion.getAll();
out.n=regs.length; out.before=before;
out.list=regs.map(z=>({id:z.primitiveId,name:z.name||z.comment||'',L:z.layer,rt:JSON.stringify(z.ruleType),poly:z.complexPolygon&&z.complexPolygon.polygon}));
out.err=err;
for(const z of regs){ if((z.name||'').indexOf('TEST')>=0||JSON.stringify(z).indexOf('TEST_POLY')>=0){ try{await eda.pcb_PrimitiveRegion.delete(z.primitiveId); out.delTest=z.primitiveId;}catch(e){} } }
return out;
