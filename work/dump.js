const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1500));
const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),r:c.rotation,
  w:(c.footprint&&mm(c.footprint.width||0))||0,h:(c.footprint&&mm(c.footprint.height||0))||0}));
const pads=(await eda.pcb_PrimitivePad.getAll()||[]).map(p=>{const pd=p.pad||{};return{n:String(p.padNumber||''),x:mm(p.x),y:mm(p.y),
  net:p.net||'', shape:pd.shape||pd.padType||'', w:mm(pd.width||pd.w||0), h:mm(pd.height||pd.h||0), rot:p.rotation||0,
  hole:(p.hole&&p.hole.diameter)?mm(p.hole.diameter):0, keys:Object.keys(pd).slice(0,12)};});
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({net:l.net||'',L:l.layer,w:mm(l.lineWidth),x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY)}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({x:mm(v.x),y:mm(v.y),net:v.net||''}));
const strs=(await eda.pcb_PrimitiveString.getAll()).map(s=>({t:s.text,x:mm(s.x),y:mm(s.y),L:s.layer,h:mm(s.fontSize||0)}));
const regs=(await eda.pcb_PrimitiveRegion.getAll()||[]).map(z=>({id:z.primitiveId,layer:z.layer,rt:z.ruleType,poly:z.complexPolygon&&z.complexPolygon.polygon}));
const pls=(await eda.pcb_PrimitivePolyline.getAll()||[]).map(p=>({L:p.layer,w:p.lineWidth}));
return {comps,pads,lines,vias,strs,regs,pls};
