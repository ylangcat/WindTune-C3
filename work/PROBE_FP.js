const out={};
const cs=await eda.pcb_PrimitiveComponent.getAll()||[];
const u1=cs.find(c=>c.designator==='U1');
out.keys=Object.keys(u1);
out.proto=Object.getOwnPropertyNames(Object.getPrototypeOf(u1)).slice(0,60);
try{ out.fpKeys=Object.keys(u1.footprint||{}); }catch(e){ out.fpErr=String(e); }
try{ out.fp=JSON.stringify(u1.footprint).slice(0,1500); }catch(e){ out.fpErr2=String(e).slice(0,200); }
try{ out.getBB=String(eda.pcb_PrimitiveComponent.getBoundingBox||eda.pcb_PrimitiveComponent.getBounds||'').slice(0,300); }catch(e){}
out.api=Object.keys(eda.pcb_PrimitiveComponent||{});
out.footAPI=Object.keys(eda).filter(k=>/footprint|Footprint/.test(k));
return out;
