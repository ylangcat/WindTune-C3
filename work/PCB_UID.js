const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1500));
const comps=await eda.pcb_PrimitiveComponent.getAll();
return comps.filter(c=>['C26','C24','C3','C4'].includes(c.designator)).map(c=>{ const o={}; for(const k of Object.keys(c)){ if(k==='pads') continue; let v=c[k]; if(typeof v==='function') continue; o[k]=(v&&typeof v==='object')?(v.uuid||v.name||JSON.stringify(v).slice(0,80)):v; } return o; });
