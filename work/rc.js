const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const comps = await eda.sch_PrimitiveComponent.getAll();
const ws = await eda.sch_PrimitiveWire.getAll();
const out = {};
for (const d of ['R11','C25','U6','C6']) {
  const c = comps.find(x=>x.designator===d);
  if (!c) { out[d]='missing'; continue; }
  const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out[d] = { id:c.primitiveId, pins: ps.map(p=>{
    const tw = ws.filter(w=>{const l=w.line||[]; for(let i=0;i<l.length;i+=2) if(Math.abs(l[i]-p.x)<1&&Math.abs(l[i+1]-p.y)<1) return true; return false;})
      .map(w=>({wid:w.primitiveId, net:w.net, line:w.line}));
    return { n:p.pinNumber, nm:p.pinName, x:p.x, y:p.y, wires:tw };
  })};
}
return out;
