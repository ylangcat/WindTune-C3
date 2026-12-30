const PCB='5a0ce3175f7b723a'; const U=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
let out={};
const imgs=await eda.pcb_PrimitiveImage.getAll();
for(const im of imgs.filter(i=>i.layer===1||i.layer===5)){
  await eda.pcb_PrimitiveImage.modify(im.primitiveId,{x:75,y:475,width:1120,height:500});
  await new Promise(r=>setTimeout(r,200));
}
let strs=await eda.pcb_PrimitiveString.getAll();
const j2=strs.find(s=>s.text==='J2'&&s.layer===3);
if(j2){ await eda.pcb_PrimitiveString.delete(j2.primitiveId); out.delJ2=true; }
await new Promise(r=>setTimeout(r,500));
await eda.pcb_Document.save();
await new Promise(r=>setTimeout(r,700));
strs=await eda.pcb_PrimitiveString.getAll(); out.strs=strs.length;
const d=await eda.pcb_Drc.checkDetailed({}); out.drc=d.totalCount;
const c={}; for(const v of (d.violations||[])){ const k=v.errorType+' | '+(v.obj1Type||v.obj2Type); c[k]=(c[k]||0)+1; } out.brk=c;
return out;
