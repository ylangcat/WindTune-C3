const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const c4=cs.find(x=>x.designator==='C4');
const ref={libraryUuid:c4.component.libraryUuid, uuid:c4.component.uuid, name:c4.component.name};
const out={ref};
try{
  const comp=await eda.sch_PrimitiveComponent.create(ref, 1050, 960, undefined, 0, false, true, false);
  const id=comp.getState_PrimitiveId ? comp.getState_PrimitiveId() : comp.primitiveId;
  out.id=id; out.designator=comp.getState_Designator?comp.getState_Designator():comp.designator;
  await new Promise(r=>setTimeout(r,500));
  await eda.sch_PrimitiveComponent.modify(id,{designator:'C26'});
  await new Promise(r=>setTimeout(r,600));
  const g=await eda.sch_PrimitiveComponent.get(id);
  out.after={d:g.designator??g.getState_Designator(), x:g.x??g.getState_X(), y:g.y??g.getState_Y(), rot:g.rotation??g.getState_Rotation()};
  const pins=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id);
  out.pins=pins.map(p=>({n:p.pinNumber??p.number,x:p.x,y:p.y}));
}catch(e){ out.err=String(e)+' '+(e&&e.message||''); }
return out;
