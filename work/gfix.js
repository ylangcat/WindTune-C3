const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => v*M;
const out = [];
try { await eda.pcb_PrimitiveLine.create('GND', 2, mm(33.38), mm(49.39), mm(28.23), mm(41.08), 20); out.push('gndlink:ok'); }
catch(e){ out.push('gndlink:'+String(e).slice(0,90)); }
await eda.pcb_Document.save().catch(()=>{});
await new Promise(r=>setTimeout(r,1000));
return out;
