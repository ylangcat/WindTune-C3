const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1000));
const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const out=[];
for(const c of comps.filter(c=>['U3','J2','U4'].includes(c.designator))){
  const ps = pads.filter(p=>p.componentId===c.primitiveId);
  out.push({d:c.designator, x:mm(c.x), y:mm(c.y), n:ps.length, raw:ps.slice(0,2).map(p=>JSON.parse(JSON.stringify(p,(k,v)=>typeof v==='function'?undefined:v))) });
}
return out;
