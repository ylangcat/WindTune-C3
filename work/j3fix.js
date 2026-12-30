const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const out = { vias:[], ant:[] };
for (const id of ['1ce59c4600f11ce6','31d2871bee197f65','6f743cf189a0734a']) {
  try { await eda.pcb_PrimitiveVia.delete(id); out.vias.push('ok'); } catch(e){ out.vias.push(String(e).slice(0,60)); }
}
// 删旧 ANT 线
const lines = await eda.pcb_PrimitiveLine.getAll();
for (const l of lines.filter(l=>l.net==='ANT')) { try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); out.ant.push('del'); } catch(e){} }
await new Promise(r=>setTimeout(r,400));
// J3 移到 (94,48)
const comps = await eda.pcb_PrimitiveComponent.getAll();
const j3 = comps.find(c=>c.designator==='J3');
await eda.pcb_PrimitiveComponent.modify(j3.primitiveId, { x: 94*M, y: 48*M, rotation: 0 });
await new Promise(r=>setTimeout(r,500));
// 新 ANT：U2.10 -> J3.5
try { await eda.pcb_PrimitiveLine.create('ANT',1, 85.51*M,42.1*M, 94*M,48*M, 20); out.ant.push('ok'); } catch(e){ out.ant.push(String(e).slice(0,70)); }
await eda.pcb_PrimitivePour.rebuildAllCopperRegions().catch(()=>{});
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1100));
const c2 = await eda.pcb_PrimitiveComponent.getAll();
const j3b = c2.find(c=>c.designator==='J3');
const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(j3b.primitiveId);
out.j3 = { x:+(j3b.x/M).toFixed(2), y:+(j3b.y/M).toFixed(2), pads: ps.map(p=>({n:String(p.padNumber), x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) };
return out;
