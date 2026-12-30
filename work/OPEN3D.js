const PCB='5a0ce3175f7b723a';
let r={};
try{ r.tab=await eda.dmt_EditorControl.openPcb3DPreview(PCB); }catch(e){ r.err=String(e).slice(0,300); }
await new Promise(x=>setTimeout(x,4000));
try{ r.info=await eda.pcb_3DPreview.getEngineInfo(); }catch(e){ r.e2=String(e).slice(0,200); }
try{ r.cam=await eda.pcb_3DPreview.getCamera(); }catch(e){ r.e3=String(e).slice(0,200); }
return r;
