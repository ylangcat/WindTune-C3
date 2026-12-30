const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const ls=await eda.pcb_PrimitiveLine.getAll();
const zero=ls.filter(l=>Math.abs(l.startX-l.endX)<0.01&&Math.abs(l.startY-l.endY)<0.01).map(l=>({id:l.primitiveId,net:l.net,L:l.layer,x:+(l.startX/M).toFixed(2),y:+(l.startY/M).toFixed(2)}));
const short=ls.filter(l=>Math.hypot(l.startX-l.endX,l.startY-l.endY)/M<0.5).map(l=>({id:l.primitiveId,net:l.net,L:l.layer,x1:+(l.startX/M).toFixed(2),y1:+(l.startY/M).toFixed(2),x2:+(l.endX/M).toFixed(2),y2:+(l.endY/M).toFixed(2)}));
return {total:ls.length,zero,short};
