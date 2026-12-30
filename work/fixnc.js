const M=39.3700787;
const log=[];
try{ await eda.pcb_PrimitiveLine.delete('6b781c175af589de'); log.push('del zero-len track'); }catch(e){ log.push({e1:String(e).slice(0,100)}); }
for(const id of ['7eecd1a6253a2eec','43f4040795e55acd','e6976ab212050dd6']){
  try{ await eda.pcb_PrimitiveLine.modify(id,{startX:76.07*M, startY:11.07*M}); log.push({fixed:id}); }
  catch(e){ log.push({e2:String(e).slice(0,100), id}); }
}
await new Promise(r=>setTimeout(r,1000));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const det=await eda.pcb_Drc.checkDetailed({});
return {log, drc:det.totalCount, state:det.state, items:(det.violations||[]).map(v=>({e:v.errorType,o:v.obj1Type}))};
