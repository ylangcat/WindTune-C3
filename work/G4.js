const M = 39.3700787, log = [], err = [];
const pads = await eda.pcb_PrimitivePad.getAll();
const p9 = pads.find(p => p.primitiveId === '198734b49709bdf5') || pads.find(p => p.padNumber === '9' && !p.net);
if (p9) {
  log.push({ before: p9.pad, at: [p9.x / M, p9.y / M], L: p9.layer });
  try {
    await eda.pcb_PrimitivePad.modify(p9.primitiveId, { pad: ['ELLIPSE', 66.9, 66.9] });
    log.push('modified');
  } catch (e) { err.push({ mod: String(e).slice(0, 120) }); }
  await new Promise(r => setTimeout(r, 400));
  const after = (await eda.pcb_PrimitivePad.getAll()).find(p => p.primitiveId === p9.primitiveId);
  log.push({ after: after && after.pad });
} else { err.push('pad9 not found'); }
// 顺便核对 4 个喇叭焊盘尺寸
const spk = (await eda.pcb_PrimitivePad.getAll()).filter(p => (p.net || '').startsWith('SPK_')).map(p => ({ n: p.padNumber, net: p.net, x: +(p.x / M).toFixed(2), y: +(p.y / M).toFixed(2), pad: p.pad }));
log.push({ spk });
await new Promise(r => setTimeout(r, 300));
return { log, err };
