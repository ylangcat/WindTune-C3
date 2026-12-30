const M=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const attrs=await eda.pcb_PrimitiveAttribute.getAll()||[];
const out={};
const r8=comps.find(c=>c.designator==='R8');
const da=attrs.find(a=>a.parentPrimitiveId===r8.primitiveId&&a.key==='Designator');
try{
  await eda.pcb_PrimitiveAttribute.modify(da.primitiveId,{x:35.4*M,y:33.8*M,fontSize:0.7*M,lineWidth:0.1*M,rotation:0});
  await new Promise(r=>setTimeout(r,300));
  const a2=(await eda.pcb_PrimitiveAttribute.getAll()||[]).find(a=>a.primitiveId===da.primitiveId);
  out.r8={x:+(a2.x/M).toFixed(2),y:+(a2.y/M).toFixed(2),rot:a2.rotation};
}catch(e){ out.err=String(e).slice(0,200); }
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saved=String(e).slice(0,100); }
return out;
