const U = 39.3700787, M = v => v*U;
const near = (a,b,tol=2) => Math.abs(a-b) <= tol;
const lines = await eda.pcb_PrimitiveLine.getAll();
const hit = lines.filter(l => l.net==='+5V' && Math.abs(l.lineWidth-10)<1 &&
  near(l.startY, M(5.25), 3) && near(l.endY, M(5.25), 3));
const log = [];
for (const l of hit) {
  try { await eda.pcb_PrimitiveLine.modify(l.primitiveId, { lineWidth: 20 });
        log.push('ok '+l.primitiveId+' '+(l.startX/U).toFixed(1)+'->'+(l.endX/U).toFixed(1)); }
  catch(e) { log.push('ERR '+e.message); }
}
return { found: hit.length, log };
