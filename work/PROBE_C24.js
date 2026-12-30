const cs=await eda.pcb_PrimitiveComponent.getAll();
const c=cs.find(x=>x.designator==='C24');
const out={};
for(const k of Object.keys(c)){ const v=c[k]; out[k]= (typeof v==='object'&&v!==null)? JSON.stringify(v).slice(0,1000) : v; }
// pads of C24
try{ out.pads=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); }catch(e){ out.padsErr=String(e); }
// attrs linked
const at=await eda.pcb_PrimitiveAttribute.getAll();
out.attrs=at.filter(a=>a.parentPrimitiveId===c.primitiveId || a.primitiveId===c.primitiveId).slice(0,6);
return out;
