const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,800));
const out = {};
for (const [k,fn] of [
  ['region', ()=>eda.pcb_PrimitiveRegion.getAll()],
  ['polyline', ()=>eda.pcb_PrimitivePolyline.getAll()],
  ['arc', ()=>eda.pcb_PrimitiveArc.getAll()],
  ['pad', ()=>eda.pcb_PrimitivePad.getAll()],
]) {
  try { const r = await fn(); out[k] = Array.isArray(r) ? r.length : typeof r; if (Array.isArray(r) && r.length) out[k+'Layers'] = [...new Set(r.map(x=>x.layer))]; }
  catch(e) { out[k] = 'ERR:'+String(e).slice(0,60); }
}
return out;
