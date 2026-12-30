const out={};
function names(o){ try{ return Object.getOwnPropertyNames(Object.getPrototypeOf(o)).filter(k=>k!=='constructor'); }catch(e){ return ['ERR:'+String(e).slice(0,50)]; } }
out.netProto = names(eda.pcb_Net);
out.padProto = names(eda.pcb_PrimitivePad);
out.docProto = names(eda.pcb_Document);
try{ out.nets=(await eda.pcb_Net.getAll()).map(n=>n.name||n.net).slice(0,50); }catch(e){ out.netsErr=String(e).slice(0,80); }
return out;
