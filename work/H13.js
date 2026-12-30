const log=[];
const PCB='5a0ce3175f7b723a';
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ log.push('saveErr:'+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,1200));
try{ await eda.dmt_EditorControl.closeDocument(PCB); log.push('closed'); }catch(e){ log.push('closeErr:'+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,2500));
try{ await eda.dmt_EditorControl.openDocument(PCB); log.push('opened'); }catch(e){ log.push('openErr:'+String(e).slice(0,80)); }
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB,40000); log.push('ready'); }catch(e){ log.push('readyErr:'+String(e).slice(0,80)); }
await new Promise(r=>setTimeout(r,6000));
const out={};
const probe=async(n,fn)=>{ try{ const v=await fn(); out[n]=Array.isArray(v)?('OK '+v.length):('null/other '+typeof v); }catch(e){ out[n]='ERR '+String(e).slice(0,60); } };
await probe('line',()=>eda.pcb_PrimitiveLine.getAll());
await probe('pad',()=>eda.pcb_PrimitivePad.getAll());
return {log, out};
