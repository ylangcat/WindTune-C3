const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const U=39.3700787;
const imgs=await eda.pcb_PrimitiveImage.getAll();
return imgs.map(i=>({id:i.primitiveId,L:i.layer,x:i.x,y:i.y,w:i.width,h:i.height,rot:i.rotation,mm:{x:+(i.x/U).toFixed(3),y:+(i.y/U).toFixed(3),w:+(i.width/U).toFixed(3),h:+(i.height/U).toFixed(3)}}));
