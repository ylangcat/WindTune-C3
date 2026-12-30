const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const all=(await eda.pcb_PrimitiveString.getAll())||[];
return all.map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:+(s.x/U).toFixed(2),y:+(s.y/U).toFixed(2),fs:+(s.fontSize/U).toFixed(2),lw:+(s.lineWidth/U).toFixed(2),rot:s.rotation||0,mir:s.mirror?1:0}));
