const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const out={api:[]};
for(const fn of ['pcb_PrimitivePolyline','pcb_BoardOutline','pcb_PrimitiveLineString','pcb_PrimitiveArc']){
  try{ const api=eda[fn]; out.api.push(fn+':'+(api?'has':'no')); if(api&&api.getAll){ const a=await api.getAll()||[]; out[fn]=a.slice(0,12).map(p=>({id:p.primitiveId,layer:p.layer,pts:(p.polygon&&p.polygon.points||p.points||[]).length,w:p.lineWidth,first:(p.polygon&&p.polygon.points&&p.polygon.points[0]||[]).map(v=>+(v/M).toFixed(2)),bbox:p.bbox||null})); } }catch(e){ out.api.push(fn+' ERR '+String(e).slice(0,80)); }
}
const drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
out.drc=drc.totalCount; out.groups=(drc.groups||[]).filter(g=>g.count).map(g=>g.name+':'+g.count);
out.comps=(await eda.pcb_PrimitiveComponent.getAll()).length;
out.vias=(await eda.pcb_PrimitiveVia.getAll()).length;
return out;
