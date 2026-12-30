const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const out={keys:Object.keys(eda).filter(k=>/layer/i.test(k))};
for(const n of ['pcb_Layer','pcb_LayerManager','pcb_Layers','pcb_Document']){
  try{ if(eda[n]) out[n]=Object.keys(eda[n]).slice(0,40); }catch(e){ out[n]='ERR '+e; }
}
try{
  const lg=eda.pcb_Layer&&eda.pcb_Layer.getAll;
  if(lg){ const r=await eda.pcb_Layer.getAll(); out.layers=(r||[]).map(x=>typeof x==='object'?{id:x.id,name:x.name,type:x.type,title:x.title}:x); }
}catch(e){ out.lerr=String(e).slice(0,200); }
return out;
