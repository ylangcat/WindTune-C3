const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const comps = await eda.sch_PrimitiveComponent.getAll();
const want = ['SW1','U5','U6','C6','C7'];
const out = [];
for (const d of want) {
  const c = comps.find(x=>x.designator===d); if(!c){ out.push({d,missing:1}); continue; }
  const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  out.push({ d, x:c.x, y:c.y, pins: ps.map(p=>({n:p.pinNumber,nm:p.pinName,x:p.x,y:p.y})) });
}
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const blocks = t.split('(\r\n').filter(b=>b.includes('-')&&!b.includes('DESIGNATOR'));
return { pins: out, nets: blocks.map(b=>b.replace(/\s+/g,' ').trim()) };
