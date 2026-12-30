const PCB='5a0ce3175f7b723a';
const r=[];
try{ await eda.pcb_Document.save(); r.push('save'); }catch(e){ r.push('save err '+String(e).slice(0,60)); }
try{ await eda.dmt_EditorControl.closeDocument(PCB); r.push('close'); }catch(e){ r.push('close err '+String(e).slice(0,60)); }
await new Promise(z=>setTimeout(z,1200));
try{ await eda.dmt_EditorControl.openDocument(PCB); r.push('open'); }catch(e){ r.push('open err '+String(e).slice(0,60)); }
await new Promise(z=>setTimeout(z,2500));
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB, 40000); r.push('ready'); }catch(e){ r.push('ready err '+String(e).slice(0,60)); }
const n=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
return {r,n};
