const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const comps = await eda.sch_PrimitiveComponent.getAll();
const d2 = comps.find(c=>c.designator==='D2');
const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(d2.primitiveId);
const ws = await eda.sch_PrimitiveWire.getAll();
const at = await eda.sch_PrimitiveAttribute.getAll();
const netLabels = at.filter(a=>a.net && String(a.net).length);
const out = { pins: pins.map(p=>({n:p.pinNumber,nm:p.pinName,x:p.x,y:p.y})), labels: [] };
for (const p of pins) {
  const tw = ws.filter(w=>{const l=w.line||[]; for(let i=0;i<l.length;i+=2) if(Math.abs(l[i]-p.x)<1&&Math.abs(l[i+1]-p.y)<1) return true; return false;})
                 .map(w=>({id:w.primitiveId, net:w.net, line:w.line}));
  out.labels.push({ pin:p.pinNumber, wires: tw });
}
// 附近所有带 net 的标签
out.nearLabels = netLabels.filter(a=>Math.abs(a.x-750)<120 && Math.abs(a.y-1055)<40)
  .map(a=>({id:a.primitiveId, net:a.net, x:+a.x.toFixed(1), y:+a.y.toFixed(1), t:a.primitiveType}));
return out;
