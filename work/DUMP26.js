const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const M=39.3700787, mm=v=>+(v/M).toFixed(4);
const safe=async(fn)=>{ try{ const r=await fn(); return r||[]; }catch(e){ return []; } };
const comps=await safe(()=>eda.pcb_PrimitiveComponent.getAll());
const attrs=await safe(()=>eda.pcb_PrimitiveAttribute.getAll());
const compsOut=comps.map(c=>{
  const as=attrs.filter(a=>a.parentPrimitiveId===c.primitiveId);
  let op={}; try{ op=typeof c.otherProperty==='string'?JSON.parse(c.otherProperty):(c.otherProperty||{}); }catch(e){}
  return {id:c.primitiveId,d:c.designator,fp:(c.footprint&&c.footprint.name)||'',x:mm(c.x),y:mm(c.y),L:c.layer,rot:c.rotation||0,uid:c.uniqueId,
    value:op['Value']||op['value']||op['LCSC Part Name']||'', props:op,
    attrs:as.map(a=>({id:a.primitiveId,key:a.key,val:String(a.value||''),x:mm(a.x),y:mm(a.y),fs:mm(a.fontSize||0),lw:mm(a.lineWidth||0),rot:a.rotation||0,mir:a.mirror?1:0}))
  };
});
const pads=(await safe(()=>eda.pcb_PrimitivePad.getAll())).map(p=>({id:p.primitiveId,pid:p.parentPrimitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer,rot:p.rotation||0,pad:p.pad,keys:Object.keys(p)}));
const lines=(await safe(()=>eda.pcb_PrimitiveLine.getAll())).map(l=>({id:l.primitiveId,net:l.net||'',L:l.layer,x1:mm(l.startX),y1:mm(l.startY),x2:mm(l.endX),y2:mm(l.endY),w:mm(l.lineWidth)}));
const vias=(await safe(()=>eda.pcb_PrimitiveVia.getAll())).map(v=>({id:v.primitiveId,net:v.net||'',x:mm(v.x),y:mm(v.y),d:mm(v.diameter||0),drill:mm(v.holeDiameter||v.drill||0),L:v.layer,keys:Object.keys(v)}));
const regions=(await safe(()=>eda.pcb_PrimitiveRegion.getAll())).map(r=>({L:r.layer,rule:r.ruleType,poly:r.complexPolygon.polygon}));
let pours=[]; try{ pours=(await eda.pcb_PrimitivePour.getAll()||[]).map(p=>({net:p.net||'',L:p.layer,id:p.primitiveId})); }catch(e){ pours=['ERR '+String(e).slice(0,100)]; }
const strs=(await safe(()=>eda.pcb_PrimitiveString.getAll())).map(s=>({id:s.primitiveId,t:s.text,L:s.layer,x:mm(s.x),y:mm(s.y),fs:mm(s.fontSize),lw:mm(s.lineWidth),rot:s.rotation||0,mir:s.mirror?1:0}));
return {comps:compsOut,pads,lines,vias,regions,pours,strs};
