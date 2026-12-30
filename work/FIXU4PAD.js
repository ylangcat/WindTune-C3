const M=39.3700787, out={};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const u4=comps.find(c=>c.designator==='U4');
const pads=(await eda.pcb_PrimitivePad.getAll()||[]).filter(p=>Math.abs(p.x-u4.x)<8*M && Math.abs(p.y-u4.y)<2*M).sort((a,b)=>String(a.padNumber).localeCompare(String(b.padNumber)));
out.before=pads.map(p=>({id:p.primitiveId,n:p.padNumber,pad:p.pad,hole:p.hole}));
for(const p of pads){
  if(String(p.padNumber)!=='1'){
    try{ await eda.pcb_PrimitivePad.modify(p.primitiveId,{pad:['ELLIPSE',66.9,66.9]}); out['m'+p.padNumber]='ok'; }catch(e){ out['m'+p.padNumber]='ERR '+String(e).slice(0,150); }
  }
}
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saveerr=String(e).slice(0,150); }
return out;
