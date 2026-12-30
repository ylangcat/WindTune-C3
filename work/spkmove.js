const U=39.3700787, M=v=>v*U, mm=v=>+(v/U).toFixed(2);
const log=[];
// 1) 竖直段终点 32.66 -> 31.9
try { await eda.pcb_PrimitiveLine.modify('25d463321df8528f', { endY: M(31.9) }); log.push('vert ok'); }
catch(e){ log.push('vert ERR '+e.message); }
// 2) 删掉 0.13mm 的小斜角
try { await eda.pcb_PrimitiveLine.delete('e6b93f2e5f686af7'); log.push('kink del ok'); }
catch(e){ log.push('kink ERR '+e.message); }
// 3) 水平段整体下移
try { await eda.pcb_PrimitiveLine.modify('271b923799740dbd',
  { startX: M(67.29), startY: M(31.9), endX: M(73.2), endY: M(31.9) }); log.push('horiz ok'); }
catch(e){ log.push('horiz ERR '+e.message); }
// 4) 斜段起点下移
try { await eda.pcb_PrimitiveLine.modify('ffc9ffd6c1b314b6', { startY: M(31.9) }); log.push('diag ok'); }
catch(e){ log.push('diag ERR '+e.message); }
await new Promise(r=>setTimeout(r,800));
const chk = (await eda.pcb_PrimitiveLine.getAll()).filter(l=>l.net==='SPK_R+')
  .map(l=>({id:l.primitiveId, w:Math.round(l.lineWidth), a:[mm(l.startX),mm(l.startY)], b:[mm(l.endX),mm(l.endY)]}));
return { log, chk };
