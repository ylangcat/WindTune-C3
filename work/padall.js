const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1200));
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const byId={}; for(const c of comps) byId[c.primitiveId]=c.designator;
const pads = await eda.pcb_PrimitivePad.getAll();
const out = (pads||[]).map(p=>({comp:byId[p.componentId]||'',num:String(p.padNumber||''),x:mm(p.x),y:mm(p.y),
  net:p.net||'',shape:p.pad&&p.pad.shape, w:mm(p.pad&&p.pad.width||0), h:mm(p.pad&&p.pad.height||0),
  hole:p.hole&&mm(p.hole.diameter||0)}));
const regs = (await eda.pcb_PrimitiveRegion.getAll())||[];
const r2 = regs.map(z=>({id:z.primitiveId,layer:z.layer,ruleType:z.ruleType,name:z.regionName||'',poly:z.complexPolygon&&z.complexPolygon.polygon}));
return {n:pads.length, pads:out, regs:r2};
