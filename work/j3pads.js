const U = 39.3700787;
const mm = v => +(v/U).toFixed(2);
const c = (await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator==='J3');
const raw = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
const pins = raw.map(p=>{
  const o={}; for (const k of Object.keys(p)) { const v=p[k]; if (typeof v!=='object'||v===null) o[k]=v; }
  return o;
});
return { compKeys: Object.keys(c), pads: pins };
