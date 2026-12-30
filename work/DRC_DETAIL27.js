const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const M=39.3700787;
const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
const conv=v=>{
  const o={};
  for(const k in v){
    let x=v[k];
    if(typeof x==='number'&&(k==='x'||k==='y')) x=+(x/M).toFixed(2);
    else if(x&&typeof x==='object'){ try{ x=JSON.stringify(x).slice(0,300); }catch(e){ x=String(x); } }
    o[k]=x;
  }
  return o;
};
return {total:r.totalCount,viol:(r.violations||[]).map(conv)};
