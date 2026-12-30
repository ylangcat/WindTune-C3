const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const vs=(await eda.pcb_PrimitiveVia.getAll())||[];
const g=vs.filter(q=>q.net==='GND').slice(0,4).map(q=>({x:+(q.x/U).toFixed(1),y:+(q.y/U).toFixed(1),sme:q.solderMaskExpansion}));
return g;
