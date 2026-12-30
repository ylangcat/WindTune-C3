const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const comps = await eda.sch_PrimitiveComponent.getAll();
const d2 = comps.find(c=>c.designator==='D2');
const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(d2.primitiveId);
const ws = await eda.sch_PrimitiveWire.getAll();
const at = await eda.sch_PrimitiveAttribute.getAll();
const near = [];
for (const p of pins) {
  const touching = ws.filter(w=>{
    const l=w.line||[];
    for (let i=0;i<l.length;i+=2) if (Math.abs(l[i]-p.x)<1 && Math.abs(l[i+1]-p.y)<1) return true;
    return false;
  }).map(w=>({id:w.primitiveId, net:w.net, line:w.line}));
  const labels = at.filter(a=>Math.abs(a.x-p.x)<60 && Math.abs(a.y-p.y)<60).map(a=>({id:a.primitiveId,t:a.primitiveType,net:a.net,x:a.x,y:a.y}));
  near.push({ n:p.pinNumber, nm:p.pinName, x:p.x, y:p.y, touching, labels });
}
return { d2:{x:d2.x,y:d2.y,rot:d2.rotation}, pins: near };
