let out={};
try{ const ls=await eda.pcb_Layer.getAllLayers(); out.ls=ls; }catch(e){ out.e=String(e).slice(0,300); }
return out;
