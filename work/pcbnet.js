const out = {};
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  let pads=[]; try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){ continue; }
  for (const p of pads) {
    const k = (p.net===null||p.net===undefined||p.net==='') ? '(NC)' : p.net;
    (out[k]=out[k]||[]).push(String(c.designator)+'.'+String(p.padNumber));
  }
}
return out;
