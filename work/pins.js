const comps = await eda.sch_PrimitiveComponent.getAll();
const out = [];
for (const c of comps) {
  let pins = [];
  try { pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e) { pins = [{pinNumber:'ERR',pinName:String(e)}]; }
  out.push({ d: c.designator, x: c.x, y: c.y, rot: c.rotation,
             pins: pins.map(p=>({ n:p.pinNumber, name:p.pinName, x:p.x, y:p.y })) });
}
return out;
