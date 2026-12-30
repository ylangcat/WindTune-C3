const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const vias=await eda.pcb_PrimitiveVia.getAll();
const bad=vias.filter(v=>!v.net||/SPK_\(/.test(v.net||'')||(v.x===0&&v.y===0));
const log=[];
for(const v of bad){ try{ await eda.pcb_PrimitiveVia.delete(v.primitiveId); log.push({delVia:v.primitiveId,net:v.net,x:mm(v.x),y:mm(v.y)}); }catch(e){} }
await new Promise(r=>setTimeout(r,500));
const lines=await eda.pcb_PrimitiveLine.getAll();
const pick=lines.filter(l=>/^SPK_|^\+5V|^MONO/.test(l.net||''));
return {log, viasLeft:(await eda.pcb_PrimitiveVia.getAll()).map(v=>({id:v.primitiveId,x:mm(v.x),y:mm(v.y),net:v.net||''})),
  lines:pick.map(l=>({id:l.primitiveId,net:l.net,L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}))};
