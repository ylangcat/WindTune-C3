const out={};
try{ const r=await eda.pcb_Document.clearRouting({type:'all'}); out.cleared=r; }catch(e){ out.cerr=String(e).slice(0,300); }
try{ out.lines=(await eda.pcb_PrimitiveLine.getAll()||[]).length; out.vias=(await eda.pcb_PrimitiveVia.getAll()||[]).length; }catch(e){ out.cnerr=String(e).slice(0,200); }
try{ const job=await eda.pcb_Document.startAutoRouting({}); out.job=job; }catch(e){ out.aerr=String(e).slice(0,500); }
return out;
