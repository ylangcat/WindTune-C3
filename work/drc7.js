await new Promise(r=>setTimeout(r,5000));
const det=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines=await eda.pcb_PrimitiveLine.getAll();
const near=(mx,my)=>lines.filter(l=>Math.abs(mm(l.startX)-mx)<4&&Math.abs(mm(l.startY)-my)<4||Math.abs(mm(l.endX)-mx)<4&&Math.abs(mm(l.endY)-my)<4)
  .map(l=>({net:l.net,L:l.layer,w:mm(l.lineWidth),a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)],id:l.primitiveId}));
return {drc:det.totalCount, state:det.state, items:(det.violations||[]).map(v=>({e:v.errorType,x:mm(v.position.x),y:mm(v.position.y),o1:v.obj1,o1t:v.obj1Type,o2:v.obj2,o2t:v.obj2Type})),
  near1:near(76.07,11.07), near2:near(61.5,14.6)};
