const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,800));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const nets = {};
for (const l of lines) nets[l.net||'(no net)'] = (nets[l.net||'(no net)']||0)+1;
return {
  total: lines.length,
  nets,
  sample: lines.slice(0,6).map(l=>({net:l.net, layer:l.layer, w:l.lineWidth, s:[Math.round(l.startX/M*10)/10, Math.round(l.startY/M*10)/10], e:[Math.round(l.endX/M*10)/10, Math.round(l.endY/M*10)/10]}))
};
