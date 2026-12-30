const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,1500));
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const r={};
const comps=[];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  let ps=[]; try{ps=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);}catch(e){}
  comps.push({d:c.designator,dev:c.device||'',fp:c.footprint||'',x:mm(c.x),y:mm(c.y),r:c.rotation,lay:c.layer, np:ps.length,
    p:ps.map(q=>({n:String(q.padNumber),x:mm(q.x),y:mm(q.y),net:q.net||'',shape:q.shape,w:mm(q.width||0),h:mm(q.height||0)}))});
}
r.comps=comps;
try{ const reg = await eda.pcb_PrimitiveRegion.getAll(); r.regions = reg.map(z=>({id:z.primitiveId,layer:z.layer,net:z.net||'',complex:z.complexPolygon?1:0})); }catch(e){r.regErr=String(e);}
try{ const st = await eda.pcb_PrimitiveString.getAll(); r.strings = st.map(s=>({id:s.primitiveId,t:s.text,x:mm(s.x),y:mm(s.y),lay:s.layer,h:mm(s.fontSize||0)})); }catch(e){r.strErr=String(e);}
try{ const pl = await eda.pcb_PrimitivePolyline.getAll(); r.polylines = pl.map(p=>({id:p.primitiveId,layer:p.layer,pts:(p.polygon||[]).length,w:p.lineWidth})); }catch(e){r.plErr=String(e);}
try{ const fl = await eda.pcb_PrimitiveFill.getAll(); r.fills = fl.map(f=>({id:f.primitiveId,layer:f.layer})); }catch(e){r.fillErr=String(e);}
return r;
