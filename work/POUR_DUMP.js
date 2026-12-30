const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const out=[];
for(const p of await eda.pcb_PrimitivePour.getAll()){
  const o={}; for(const k of Object.keys(p)){ if(k.startsWith('_')||k==='async')continue; const v=p[k]; if(typeof v==='function')continue; o[k]=(v&&typeof v==='object')?v:v; }
  out.push(o);
}
return out;
