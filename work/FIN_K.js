const U=39.3700787;
let r=null,e=null;
try{ await eda.pcb_PrimitiveString.modify('cc1bd8851de3107a',{x:11.05*U,y:36.2*U}); }catch(ex){ e=String(ex).slice(0,200); }
await new Promise(r=>setTimeout(r,500));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(ex){ sav='ERR '+String(ex).slice(0,100); }
const strs=await eda.pcb_PrimitiveString.getAll();
const comps=await eda.pcb_PrimitiveComponent.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
let drc={}; try{ const d=await eda.pcb_Drc.checkDetailed({}); drc={total:d.totalCount, types:(d.violations||[]).map(v=>v.ruleName+'/'+v.errorType)}; }catch(ex){ drc.err=String(ex).slice(0,150); }
return {e,sav,nStr:strs.length,nComp:comps.length,nLine:lines.length,nVia:vias.length,drc};
