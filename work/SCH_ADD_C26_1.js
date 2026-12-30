const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const c4=cs.find(x=>x.designator==='C4');
const ref=JSON.parse(c4.component);
const out={ref};
try{
  const comp=await eda.sch_PrimitiveComponent.create(ref, 1050, 760, undefined, 0, false, true, false);
  out.id=comp.primitiveId;
  out.designator=comp.designator;
  out.x=comp.x; out.y=comp.y;
  const pins=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(comp.primitiveId);
  out.pins=pins.map(p=>({n:p.padNumber??p.number,x:p.x,y:p.y,id:p.primitiveId}));
}catch(e){ out.err=String(e)+' '+(e&&e.message||''); }
return out;
