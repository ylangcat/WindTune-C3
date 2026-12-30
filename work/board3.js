const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,1000));
const M = 39.3700787, W = 100*M, H = 70*M;
const log = [];
try {
  const poly = await eda.pcb_MathPolygon.createPolygon([[0,0],[W,0],[W,H],[0,H]]);
  const r = await eda.pcb_PrimitivePolyline.create({ net:'', layer:11, lineWidth:5, polygon: poly });
  log.push({ outline: !!r });
} catch(err) { log.push({ outlineErr: String(err) }); }
return { log };
