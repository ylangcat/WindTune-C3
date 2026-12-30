const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const u3=comps.find(c=>c.designator==='U3');
const out={};
if(u3){
  out.u3={id:u3.primitiveId, x:mm(u3.x), y:mm(u3.y), rot:u3.rotation||0, L:u3.layer,
    fp:(u3.footprint&&u3.footprint.name)||'', fpKeys:Object.keys(u3.footprint||{}),
    op:u3.otherProperty||null};
  try{ const ps=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u3.primitiveId);
    out.pins=(ps||[]).map(p=>({n:String(p.padNumber), net:p.net||'', x:mm(p.x), y:mm(p.y), L:p.layer, pad:p.pad||null, hole:p.hole?JSON.stringify(p.hole):null}));
  }catch(e){ out.pinErr=String(e).slice(0,80); }
}
// 所有图层上的线（找模块外框）
const lines=await eda.pcb_PrimitiveLine.getAll();
out.other={};
for(const l of lines){
  const lay=l.layer;
  if(lay===1||lay===2) continue;
  const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  if(x1>70&&x1<96&&y1>5&&y1<30 || x2>70&&x2<96&&y2>5&&y2<30){
    out.other[l.primitiveId]={lay, w:+mm(l.lineWidth).toFixed(3), x1,y1,x2,y2};
  }
}
out.nOther=Object.keys(out.other).length;
return out;
