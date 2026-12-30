await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,300));
const ss=await eda.pcb_PrimitiveString.getAll();
return ss.filter(s=>s.text.includes('·')||s.text.includes('WindTune')||s.layer===4).slice(0,12).map(s=>({t:s.text,font:s.fontFamily,fs:Math.round(s.fontSize/39.3700787*100)/100,lw:Math.round(s.lineWidth/39.3700787*100)/100,L:s.layer,x:Math.round(s.x/39.3700787*100)/100,y:Math.round(s.y/39.3700787*100)/100}));
