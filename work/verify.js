const U=39.3700787, mm=v=>+(v/U).toFixed(2);
try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch(e){}
await new Promise(r=>setTimeout(r,3000));
const runs=[];
for (let i=0;i<3;i++){
  let d=null; try { d=await eda.pcb_Drc.checkDetailed({}); } catch(e){}
  runs.push([d&&d.state, d&&d.totalCount, ((d&&d.violations)||[]).map(x=>x.errorType+' '+x.obj1+'/'+x.obj2)]);
  await new Promise(r=>setTimeout(r,1200));
}
const lines = await eda.pcb_PrimitiveLine.getAll();
const p5thin = lines.filter(l=>l.net==='+5V' && l.lineWidth<15.9)
  .map(l=>({w:Math.round(l.lineWidth), len:+(Math.hypot(l.endX-l.startX,l.endY-l.startY)/U).toFixed(1)}))
  .sort((a,b)=>b.len-a.len);
const gthin = lines.filter(l=>l.net==='GND' && l.lineWidth<15.9)
  .map(l=>({w:Math.round(l.lineWidth), len:+(Math.hypot(l.endX-l.startX,l.endY-l.startY)/U).toFixed(1)}))
  .filter(x=>x.len>=8).sort((a,b)=>b.len-a.len);
const vias = await eda.pcb_PrimitiveVia.getAll();
return { runs, p5thin, gthin, nVia:vias.length, nLine:lines.length };
