const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1200));
const log=[];
const regs = await eda.pcb_PrimitiveRegion.getAll()||[];
for (const z of regs){
  try { await eda.pcb_PrimitiveRegion.delete(z.primitiveId); log.push({del:z.primitiveId, poly:z.complexPolygon&&z.complexPolygon.polygon}); }
  catch(e){ log.push({err:String(e).slice(0,120), id:z.primitiveId}); }
}
await new Promise(r=>setTimeout(r,800));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){ log.push({rebuild:String(e).slice(0,100)}); }
await new Promise(r=>setTimeout(r,3000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ log.push({save:String(e).slice(0,100)}); }
const left = await eda.pcb_PrimitiveRegion.getAll()||[];
log.push({leftRegions:left.length});
return log;
