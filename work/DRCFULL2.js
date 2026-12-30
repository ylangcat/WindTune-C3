const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,500));
const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
const M=39.3700787, mm=o=>{ try{ const c=JSON.parse(JSON.stringify(o)); if(c&&typeof c==='object'){ for(const k of ['x','y']) if(typeof c[k]==='number') c[k]=+(c[k]/M).toFixed(2); } return c; }catch(e){ return String(o).slice(0,200); } };
return {total:r.totalCount, state:r.state, failed:r.failedItems, viol:(r.violations||[]).slice(0,20).map(v=>Object.fromEntries(Object.entries(v).map(([k,x])=>[k, typeof x==='number'&&(k==='x'||k==='y')?+(x/M).toFixed(2):x])))};
