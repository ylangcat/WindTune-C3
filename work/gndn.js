const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787;
const lines = await eda.pcb_PrimitiveLine.getAll();
const box = (l,x1,y1,x2,y2)=>{ const s=[l.startX/M,l.startY/M], e=[l.endX/M,l.endY/M];
  return (s[0]>=x1&&s[0]<=x2&&s[1]>=y1&&s[1]<=y2) || (e[0]>=x1&&e[0]<=x2&&e[1]>=y1&&e[1]<=y2); };
const near33 = lines.filter(l=>box(l,26,34,40,70)).map(l=>({net:l.net||'-', L:l.layer, w:l.lineWidth,
  s:[+(l.startX/M).toFixed(2),+(l.startY/M).toFixed(2)], e:[+(l.endX/M).toFixed(2),+(l.endY/M).toFixed(2)]}));
return { n: near33.length, list: near33 };
