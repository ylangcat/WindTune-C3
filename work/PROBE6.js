const out={};
try{ out.modSig=String(eda.pcb_PrimitivePolyline.modify).slice(0,700); }catch(e){ out.e=String(e); }
try{ out.stateP=String(Object.getPrototypeOf(Object.getPrototypeOf(eda.pcb_PrimitivePolyline)).setState_Polygon).slice(0,400);}catch(e){out.e2=String(e);}
return out;
