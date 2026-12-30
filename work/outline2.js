const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,700));
const M = 39.3700787, W = 100*M, H = 70*M;
const tries = [
  { tag:'flat',   arg:{ polygon: [0,0,W,0,W,H,0,H] } },
  { tag:'nested', arg:{ polygon: [[0,0],[W,0],[W,H],[0,H],[0,0]] } },
  { tag:'closed', arg:{ polygon: { points:[[0,0],[W,0],[W,H],[0,H]], closed:true } } }
];
const res = {};
for (const t of tries) {
  try { const p = await eda.pcb_MathPolygon.createPolygon(t.arg); res[t.tag] = !!p; if (p) { const r = await eda.pcb_PrimitivePolyline.create({ net:'', layer:11, lineWidth:5, polygon:p }); res[t.tag+'_created'] = !!r; break; } }
  catch(e) { res[t.tag] = String(e).slice(0,80); }
}
return res;
