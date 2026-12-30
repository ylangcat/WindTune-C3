const U = 39.3700787, mm = v => +(v/U).toFixed(2);
const out = [];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  let pads=[]; try { const p = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); if (Array.isArray(p)) pads=p; } catch(e){}
  const fp = (c.footprint && (c.footprint.name||c.footprint)) || '';
  out.push({ des:c.designator, name:c.name||'', fp: String(fp), n:pads.length,
    nets: pads.map(p=>String(p.padNumber)+'='+(p.net||'NC')).join(' ') });
}
out.sort((a,b)=>a.des.localeCompare(b.des));
return out;
