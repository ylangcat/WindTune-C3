const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,700));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const ant = lines.filter(l=>l.net==='ANT').map(l=>({
  layer:l.layer, w:l.lineWidth,
  s:[+(l.startX/M).toFixed(1), +(l.startY/M).toFixed(1)],
  e:[+(l.endX/M).toFixed(1), +(l.endY/M).toFixed(1)]
}));
return { n: ant.length, ant };
