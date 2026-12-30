const M = 39.3700787, log = [], err = [];
const targets = (await eda.pcb_PrimitivePad.getAll()).filter(p => {
  const x = p.x / M, y = p.y / M;
  const isPad9 = String(p.padNumber) === '9' && !(p.net || '');
  const isSpk = ['SPK_L+', 'SPK_L-', 'SPK_R+', 'SPK_R-'].includes(p.net) && Math.abs(y - 34) < 0.2;
  return isPad9 || isSpk;
});
log.push({ count: targets.length });
for (const p of targets) {
  try {
    await eda.pcb_PrimitivePad.modify(p.primitiveId, { pad: ['ELLIPSE', 1.7, 66.9] });
    log.push({ mod: p.primitiveId + ' ' + (p.net || '-') });
  } catch (e) { err.push({ id: p.primitiveId, e: String(e).slice(0, 90) }); }
}
await new Promise(r => setTimeout(r, 600));
const after = (await eda.pcb_PrimitivePad.getAll()).filter(p => targets.some(t => t.primitiveId === p.primitiveId));
log.push({ now: after.map(p => ({ n: p.padNumber, net: p.net || '-', pad: p.pad })) });
await new Promise(r => setTimeout(r, 400));
return { log, err };
