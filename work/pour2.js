const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => +(v*M).toFixed(3);
const out = {};
let poly = null;
try { poly = await eda.pcb_MathPolygon.createPolygon(['R', mm(0.6), mm(69.4), mm(98.8), mm(68.8), 0, 0]); out.poly = !!poly; }
catch(e) { out.polyErr = String(e).slice(0,140); }
if (poly) {
  try {
    const p = await eda.pcb_PrimitivePour.create('GND', 2, poly, undefined, undefined, 'GND_BOT', 1, 8);
    out.created = !!p;
  } catch(e) { out.createErr = String(e).slice(0,160); }
}
if (out.created) {
  try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.rebuilt = true; } catch(e){ out.rebuildErr = String(e).slice(0,140); }
}
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1500));
try { out.pours = (await eda.pcb_PrimitivePour.getAll()||[]).length; } catch(e){}
try { out.fills = (await eda.pcb_PrimitivePoured.getAll()||[]).length; } catch(e){}
return out;
