const U=39.3700787, mm=v=>+(v/U).toFixed(3), M=39.3700787;
const pads=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0);
const lines=await eda.pcb_PrimitiveLine.getAll();
const out=[];
for(const l of lines){
  for(const end of ['start','end']){
    const ex = end==='start'?l.startX:l.endX, ey = end==='start'?l.startY:l.endY;
    for(const p of pads){
      const d = Math.hypot(p.x-ex, p.y-ey)/U; // mm
      if (d>0.02 && d<1.2 && l.net===p.net){
        out.push({id:l.primitiveId, net:l.net, end, from:[mm(ex),mm(ey)], to:[mm(p.x),mm(p.y)], d:+d.toFixed(3), pad:String(p.padNumber)});
      }
    }
  }
}
return out;
