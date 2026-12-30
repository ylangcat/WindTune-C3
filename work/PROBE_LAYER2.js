const out={};
try{ out.m=Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_Layer)); }catch(e){ out.e=String(e); }
try{ out.own=Object.keys(eda.pcb_Layer); }catch(e){}
try{ out.s=eda.pcb_Layer.toString().slice(0,500); }catch(e){}
return out;
