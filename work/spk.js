const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines=await eda.pcb_PrimitiveLine.getAll();
const spk=lines.filter(l=>/^SPK_/.test(l.net||'')).map(l=>({id:l.primitiveId,net:l.net,L:l.layer,w:mm(l.lineWidth),
  a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
return {n:spk.length, spk};
