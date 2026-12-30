try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch(e){}
await new Promise(r=>setTimeout(r,2500));
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
let simple=null; try { simple = await eda.pcb_Drc.check(false,false,false); } catch(e){}
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){}
const lines = await eda.pcb_PrimitiveLine.getAll();
const pw = {};
for (const l of lines) { const k=l.net||'(NC)'; (pw[k]=pw[k]||[]).push(Math.round(l.lineWidth*10)/10); }
const stat = {};
for (const k of Object.keys(pw)) stat[k] = [...new Set(pw[k])].sort((a,b)=>a-b);
// 重新导出几何
const comps = [];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  let ps=[]; try { ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){}
  comps.push({ d:c.designator, x:mm(c.x), y:mm(c.y), r:c.rotation, n:ps.length,
    p: ps.map(q=>({n:String(q.padNumber), x:mm(q.x), y:mm(q.y), net:q.net||''})) });
}
const L2 = lines.map(l=>({n:l.net||'', L:l.layer, w:Math.round(l.lineWidth*10)/10,
  x1:mm(l.startX), y1:mm(l.startY), x2:mm(l.endX), y2:mm(l.endY)}));
const vias = (await eda.pcb_PrimitiveVia.getAll()).map(v=>({x:mm(v.x), y:mm(v.y), n:v.net||''}));
return { simple, state:det&&det.state, total:det&&det.totalCount, stat, comps, lines:L2, vias, nComp:comps.length, nLine:L2.length, nVia:vias.length };
