const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const ps = await eda.pcb_PrimitivePour.getAll();
const out = [];
for (const p of ps) {
  out.push({
    id: p.primitiveId,
    keys: Object.keys(p),
    layer: p.layer, net: p.net, rule: p.ruleName || p.ruleType,
    poly: p.complexPolygon && p.complexPolygon.getSource ? p.complexPolygon.getSource() : null,
    str: (() => { try { return JSON.stringify(p, (k, v) => (k === 'complexPolygon' ? 'CP' : v)).slice(0, 1500); } catch (e) { return '' + e; } })(),
  });
}
return out;
