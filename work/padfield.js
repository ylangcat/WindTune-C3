const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(x=>setTimeout(x,600));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const u7 = comps.find(c=>c.designator==='U7');
const pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u7.primitiveId);
return { keys: Object.keys(pads[0]||{}), first: pads[0], all: pads.map(p=>({ num: p.number ?? p.padNumber ?? p.pinNumber ?? p.name, net:p.net, x:Math.round(p.x), y:Math.round(p.y) })) };
