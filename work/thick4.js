const log = [];
for (const [id, tag] of [['571cfef616d55f45','GND 19.6mm'],['0534b31e423218cf','GND 19.4mm']]) {
  try { await eda.pcb_PrimitiveLine.modify(id, { lineWidth: 20 }); log.push('ok '+tag+' -> 20mil'); }
  catch(e) { log.push('FAIL '+tag+' '+e.message); }
}
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch(e){}
await new Promise(r=>setTimeout(r,2000));
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){ det={err:e.message}; }
return { log, state:det&&det.state, total:det&&det.totalCount };
