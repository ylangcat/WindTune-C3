const ids=['bf26f3e942faeb8dpad3','bf26f3e942faeb8dpad4','bf26f3e942faeb8dpad6','bf26f3e942faeb8dpad7','bf26f3e942faeb8dpad8'];
const log=[];
for(const id of ids){
  try{ await eda.pcb_PrimitivePad.modify(id,{pad:['ELLIPSE',66.9,66.9]}); log.push({id,ok:1}); }
  catch(e){ log.push({id,err:String(e).slice(0,100)}); }
}
await new Promise(r=>setTimeout(r,800));
const after=(await eda.pcb_PrimitivePad.getAll()).filter(p=>ids.includes(p.primitiveId)).map(p=>({id:p.primitiveId,pad:p.pad}));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){ log.push({reb:e}) }
await new Promise(r=>setTimeout(r,4000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const det=await eda.pcb_Drc.checkDetailed({});
return {log, after, drc:det.totalCount, state:det.state, items:(det.violations||[]).map(v=>({r:v.ruleName,e:v.errorType,x:Math.round(v.position.x),y:Math.round(v.position.y),md:v.minDistance,o2:v.obj2Type}))};
