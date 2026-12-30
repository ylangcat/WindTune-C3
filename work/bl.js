const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,800));
const M = 39.3700787;
const out = {};
try {
  const b = await eda.pcb_Primitive.getPrimitiveBoardLine();
  out.raw = b;
  if (Array.isArray(b)) out.mm = b.map(x=>[+(x[0]/M).toFixed(2), +(x[1]/M).toFixed(2)]);
} catch(e) { out.err = String(e).slice(0,200); }
try { const z = await eda.pcb_Document.zoomToBoardOutline(); out.zoom = z; } catch(e) { out.zoomErr = String(e).slice(0,120); }
return out;
