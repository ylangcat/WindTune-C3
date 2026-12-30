try{ await eda.pcb_PrimitiveRegion.delete('fc1e5fcba9d5c079'); }catch(e){}
await new Promise(r=>setTimeout(r,700));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,6000));
try{ await eda.pcb_Document.save(); }catch(e){}
await new Promise(r=>setTimeout(r,2000));
const d=await eda.pcb_Drc.checkDetailed({});
const t={};for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type;t[k]=(t[k]||0)+1;}
return {drc:d.totalCount,kinds:t,regs:((await eda.pcb_PrimitiveRegion.getAll())||[]).length};