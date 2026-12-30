const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,1200));
const getAll = async () => { for (let i=0;i<6;i++){ const c = await eda.pcb_PrimitiveComponent.getAll(); if (Array.isArray(c) && c.length) return c; await new Promise(x=>setTimeout(x,700)); } return []; };
const M = 39.3700787, W = 100*M, H = 70*M;
const log = [];
let comps = await getAll();
log.push({ comps: comps.length });
const outlineExists = () => getAll().then(c=>c.length); // placeholder
// 板框
try {
  const r = await eda.pcb_PrimitivePolyline.create({ net:'', layer:11, lineWidth:5, polygon:{ points:[[0,0],[W,0],[W,H],[0,H]] } });
  log.push({ outline: !!r });
} catch(err) { log.push({ outlineErr:String(err) }); }
return { log, designators: comps.map(c=>c.designator).join(',') };
