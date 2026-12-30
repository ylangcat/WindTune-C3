const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const proto=o=>{ let out=[]; let p=o; let depth=0; while(p&&p!==Object.prototype&&depth<4){ out=out.concat(Object.getOwnPropertyNames(p)); p=Object.getPrototypeOf(p); depth++; } return [...new Set(out)].filter(k=>k!=='constructor'); };
const r={};
r.imgProto=proto(eda.pcb_PrimitiveImage);
r.regionProto=proto(eda.pcb_PrimitiveRegion);
r.polylineProto=proto(eda.pcb_PrimitivePolyline);
r.fillProto=proto(eda.pcb_PrimitiveFill);
r.layerProto=proto(eda.pcb_Layer);
r.pcbPrimitiveProto=proto(eda.pcb_Primitive);
r.docProto=proto(eda.pcb_Document);
try{ const imgs=await eda.pcb_PrimitiveImage.getAll(); r.imgs=(imgs||[]).map(i=>{ const o={}; for(const k in i){ try{ const v=i[k]; o[k]= (v&&typeof v==='object')? JSON.stringify(v).slice(0,200): v; }catch(e){} } return o; }); }catch(e){ r.imgsErr=String(e).slice(0,200); }
try{ r.layerList=await eda.pcb_Layer.getAllLayers?.() || await eda.pcb_Layer.list?.() || null; }catch(e){ r.layerErr=String(e).slice(0,200); }
return r;
