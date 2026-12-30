const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const M=39.3700787, mm=v=>+(v/M).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const all=await eda.pcb_PrimitivePad.getAll();
const used=new Set(); const out={};
for(const c of comps){
  let pins=[]; try{ pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); }catch(e){ out['ERR_'+c.designator]=String(e).slice(0,100); }
  out[c.designator]=(pins||[]).map(p=>{ used.add(p.primitiveId); return {id:p.primitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,rot:p.rotation||0,pad:p.pad,hole:mm(p.hole||0),ht:Array.isArray(p.hole)?[mm(p.hole[0]),mm(p.hole[1])]:null,pt:p.padType}; });
}
const orphans=all.filter(p=>!used.has(p.primitiveId)).map(p=>({id:p.primitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,rot:p.rotation||0,pad:p.pad,hole:p.hole,pt:p.padType}));
return {comps:out, orphans};
