const proj = await eda.dmt_Project.getCurrentProjectInfo();
const PAGE = 'e98faaf326b0ff2a', PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,600));
const comps = await eda.sch_PrimitiveComponent.getAll();
const sch = {};
for (const c of comps) {
  const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  sch[c.designator] = { fp:(c.footprint||{}).name||'', pins: ps.map(p=>String(p.pinNumber)).sort() };
}
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const pcs = await eda.pcb_PrimitiveComponent.getAll();
const pcb = {};
for (const c of pcs) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  pcb[c.designator] = { fp:(c.footprint||{}).name||'', pads: ps.map(p=>String(p.padNumber)).sort() };
}
const mism = [];
for (const d in sch) {
  const a = sch[d].pins, b = (pcb[d]||{}).pads || [];
  const onlySch = a.filter(x=>!b.includes(x));
  const onlyPcb = b.filter(x=>!a.includes(x));
  if (onlySch.length || onlyPcb.length || a.length!==b.length)
    mism.push({ d, schPins:a.join(','), pcbPads:b.join(','), onlySch, onlyPcb, fpSch:sch[d].fp, fpPcb:(pcb[d]||{}).fp });
}
return { mism };
