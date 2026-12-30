const PCB = '5a0ce3175f7b723a';
try { await eda.dmt_EditorControl.openDocument(PCB); } catch(e){}
try { await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000); } catch(e){}
await new Promise(r=>setTimeout(r,800));
async function pinsOf(cid){
  for (let i=0;i<4;i++){
    try { const p = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid); if (Array.isArray(p)) return p; } catch(e){}
    await new Promise(r=>setTimeout(r,400));
  }
  return [];
}
const out = {}; let skip=[];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  const pads = await pinsOf(c.primitiveId);
  if (!pads.length) { skip.push(c.designator); continue; }
  for (const p of pads) {
    const k = (!p.net) ? '(NC)' : String(p.net);
    (out[k]=out[k]||[]).push(String(c.designator)+'.'+String(p.padNumber));
  }
}
return { nets: out, skipped: skip };
