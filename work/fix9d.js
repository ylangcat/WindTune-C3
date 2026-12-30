const log = [];
// 这条 +5V 段正好压在一个过孔上，空间不够，回退成 10mil（它只是给 WS2812B 供电的支线，电流 <60mA）
try { await eda.pcb_PrimitiveLine.modify('9da2efd045856996', { lineWidth: 10 }); log.push('revert 9da2 -> 10mil'); }
catch(e){ log.push('FAIL '+e.message); }
// 查这个过孔到底是谁
const v = (await eda.pcb_PrimitiveVia.getAll()).find(x=>x.primitiveId==='4177bfce4e9eb5fc');
log.push('via net='+(v?v.net:'not found')+' at ('+((v? v.x/39.37:0).toFixed(2))+','+((v? v.y/39.37:0).toFixed(2))+')');
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch(e){}
await new Promise(r=>setTimeout(r,2000));
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){}
return { log, state:det&&det.state, total:det&&det.totalCount };
