const out={};
try{ out.keys=Object.keys(eda).filter(k=>/pcb_Primitive|Document|Editor|Line|Arc|Board|Outline/i.test(k)); }catch(e){ out.e=String(e); }
try{ out.lineKeys=Object.keys(eda.pcb_PrimitiveLine||{}); }catch(e){}
return out;
