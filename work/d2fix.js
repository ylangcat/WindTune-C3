const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const d2 = comps.find(c=>c.designator==='D2');
const log = [];
// 1) 旋转 180
await eda.pcb_PrimitiveComponent.modify(d2.primitiveId, { rotation: 180 });
await new Promise(r=>setTimeout(r,600));
// 2) 重读焊盘并改网络
const comps2 = await eda.pcb_PrimitiveComponent.getAll();
const d2b = comps2.find(c=>c.designator==='D2');
const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(d2b.primitiveId);
const want = { '1':'+5V', '2':'', '3':'GND', '4':'RGB_DIN' };
for (const p of pads) {
  const n = String(p.padNumber);
  if (!(n in want)) continue;
  const target = want[n];
  if ((p.net||'') === target) { log.push({pad:n, skip:'already', net:target}); continue; }
  await eda.pcb_PrimitivePad.modify(p.primitiveId, { net: target });
  log.push({ pad:n, from:p.net||'-', to: target||'(none)' });
}
await new Promise(r=>setTimeout(r,900));
const comps3 = await eda.pcb_PrimitiveComponent.getAll();
const d2c = comps3.find(c=>c.designator==='D2');
const pads3 = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(d2c.primitiveId);
return { log, rot:d2c.rotation, pads: pads3.map(p=>({n:String(p.padNumber), net:p.net||'', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) };
