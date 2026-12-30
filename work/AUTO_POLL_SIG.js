const out={};
try{ out.lines=(await eda.pcb_PrimitiveLine.getAll()||[]).length; out.vias=(await eda.pcb_PrimitiveVia.getAll()||[]).length; }catch(e){}
try{ const s=await eda.pcb_Document.getAutoJobStatus('autoroute-2'); out.status=s; }catch(e){ out.serr=String(e).slice(0,300); }
return out;
