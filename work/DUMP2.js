await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,300));
const pads=await eda.pcb_PrimitivePad.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const comps=await eda.pcb_PrimitiveComponent.getAll();
const getProps=o=>{const r={}; for(const k in o){ if(k.startsWith('_'))continue; const v=o[k]; if(typeof v!=='function'&&typeof v!=='object') r[k]=v; } return r;};
return {pad0:getProps(pads[0]), line0:getProps(lines[0]), via0:getProps(vias[0]), comp0:getProps(comps[0]), padKeys:Object.keys(pads[0]), lineKeys:Object.keys(lines[0])};
