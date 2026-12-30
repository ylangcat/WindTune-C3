const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,700));
const M = 39.3700787, W = 100*M, H = 70*M;
const out = {};
let poly = null;
try { poly = await eda.pcb_MathPolygon.createPolygon({ polygon: [[0,0],[W,0],[W,H],[0,H]] }); out.a = !!poly; } catch(e) { out.aErr = String(e); }
if (!poly) { try { poly = await eda.pcb_MathPolygon.createPolygon([[0,0],[W,0],[W,H],[0,H]]); out.b = !!poly; } catch(e) { out.bErr = String(e); } }
if (poly) {
  try { const r = await eda.pcb_PrimitivePolyline.create({ net:'', layer:11, lineWidth:5, polygon: poly }); out.created = !!r; }
  catch(e) { out.createErr = String(e); }
}
return out;
