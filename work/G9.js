const M = 39.3700787, log = [], err = [];
const pads = await eda.pcb_PrimitivePad.getAll();
const fix = [];
for (const p of pads) {
  const y = p.y / M;
  const isPad9 = String(p.padNumber) === '9' && !(p.net || '');
  const isSpk = ['SPK_L+', 'SPK_L-', 'SPK_R+', 'SPK_R-'].includes(p.net) && Math.abs(y - 34) < 0.2;
  if (isPad9 || isSpk) fix.push([p.primitiveId, ['ELLIPSE', 66.9, 66.9]]);
  // U1.9 = 2.8 x 1.8mm 矩形，被误改，恢复原值
  if (String(p.padNumber) === '9' && Math.abs(p.x / M - 65.55) < 0.1 && Math.abs(y - 41.91) < 0.1) {
    fix.push([p.primitiveId, ['RECT', 110.2, 70.9, 0]]);
  }
}
for (const [id, pad] of fix) {
  try { await eda.pcb_PrimitivePad.modify(id, { pad }); log.push({ id, pad }); }
  catch (e) { err.push({ id, e: String(e).slice(0, 80) }); }
}
await new Promise(r => setTimeout(r, 600));
const chk = (await eda.pcb_PrimitivePad.getAll()).filter(p => fix.some(f => f[0] === p.primitiveId))
  .map(p => ({ n: p.padNumber, net: p.net || '-', at: [+(p.x / M).toFixed(1), +(p.y / M).toFixed(1)], pad: p.pad }));
log.push({ now: chk });
return { log, err };
