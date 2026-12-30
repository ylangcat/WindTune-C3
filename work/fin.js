const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,700));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
// 5V/VSYS 主干最粗线，以及 ANT 走线长度
let antLen = 0;
for (const l of lines) if (l.net==='ANT') antLen += Math.hypot(l.endX-l.startX, l.endY-l.startY)/M;
const thick = lines.filter(l=>l.lineWidth>=30).map(l=>({net:l.net, mm:+(l.lineWidth*0.0254).toFixed(2)}));
const thickNets = {};
for (const t of thick) thickNets[t.net]=(thickNets[t.net]||0)+1;
return { antLen:+antLen.toFixed(1), thickNets, thickCount: thick.length };
