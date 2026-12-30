const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const out = { delAnt:[], delGnd:[] };
let lines = await eda.pcb_PrimitiveLine.getAll();
for (const l of lines.filter(l=>l.net==='ANT')) {
  try { await eda.pcb_PrimitiveLine.delete(l.primitiveId); out.delAnt.push('ok'); } catch(e){ out.delAnt.push('x'); }
}
// 旧 SMA 的四脚接地环（顶层）
const ringIds = ['1d66074bb2777f40','ac43366871901b21','6480e85da0befafb'];
for (const id of ringIds) {
  try { await eda.pcb_PrimitiveLine.delete(id); out.delGnd.push('ok'); } catch(e){ out.delGnd.push('x'); }
}
await new Promise(r=>setTimeout(r,500));
// 移动 J3
const comps = await eda.pcb_PrimitiveComponent.getAll();
const j3 = comps.find(c=>c.designator==='J3');
await eda.pcb_PrimitiveComponent.modify(j3.primitiveId, { x: 96*M, y: 42.1*M, rotation: 0 });
await new Promise(r=>setTimeout(r,600));
// 新增 ANT 短线
try { await eda.pcb_PrimitiveLine.create('ANT', 1, 85.51*M, 42.1*M, 96*M, 42.1*M, 20); out.ant='ok'; } catch(e){ out.ant=String(e).slice(0,90); }
await eda.pcb_PrimitivePour.rebuildAllCopperRegions().catch(()=>{});
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1200));
const c2 = await eda.pcb_PrimitiveComponent.getAll();
const j3b = c2.find(c=>c.designator==='J3');
const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(j3b.primitiveId);
out.j3 = { x:+(j3b.x/M).toFixed(2), y:+(j3b.y/M).toFixed(2), pads: ps.map(p=>({n:String(p.padNumber), net:p.net||'-', x:+(p.x/M).toFixed(2), y:+(p.y/M).toFixed(2)})) };
const l2 = await eda.pcb_PrimitiveLine.getAll();
out.antTraces = l2.filter(l=>l.net==='ANT').map(l=>({s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)], e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
return out;
