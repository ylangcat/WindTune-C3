const out={};
try{ await eda.dmt_EditorControl.openDocument('af35700933b3566c'); out.opened=1; await eda.dmt_EditorControl.waitForDocumentReady('af35700933b3566c',20000); await new Promise(r=>setTimeout(r,2500)); }catch(e){ out.err=String(e).slice(0,150); }
try{ out.pads=(await eda.pcb_PrimitivePad.getAll()).length; }catch(e){ out.padErr=String(e).slice(0,100); }
try{ out.comps=(await eda.pcb_PrimitiveComponent.getAll()).length; }catch(e){}
return out;
