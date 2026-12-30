const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=(await eda.pcb_PrimitiveComponent.getAll()).map(c=>({d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation||0,fp:(c.footprint&&c.footprint.name)||''}));
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null}));
const lines=(await eda.pcb_PrimitiveLine.getAll()).map(l=>({net:l.net||'',L:l.layer,w:mm(l.lineWidth),x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY)}));
const vias=(await eda.pcb_PrimitiveVia.getAll()).map(v=>({net:v.net||'',x:mm(v.x),y:mm(v.y),dia:+(v.outerDia?mm(v.outerDia):0.6)}));
let strs=[];
try{ const S=await eda.pcb_PrimitiveString.getAll();
  strs=S.map(s=>({t:s.text||s.content||'',x:mm(s.x),y:mm(s.y),L:s.layer}));
}catch(e){ strs=[]; }
const regs=(await eda.pcb_PrimitiveRegion.getAll()).map(z=>({id:z.primitiveId,L:z.layer,rt:JSON.stringify(z.ruleType),poly:(z.complexPolygon&&z.complexPolygon.polygon)||null}));
return {comps,padList:pads,pads,lines,vias,strs,regs};
