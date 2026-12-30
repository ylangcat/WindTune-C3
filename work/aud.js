const U=39.3700787, mm=v=>+(v/U).toFixed(1);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const map = {};
for (const c of comps) {
  let ps=[]; try { ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){}
  for (const p of ps) { const k=p.net||'(NC)'; (map[k]=map[k]||[]).push(c.designator+'.'+p.padNumber+'@('+mm(p.x)+','+mm(p.y)+')'); }
}
const keys = ['MONO','PAM_L','PAM_R','AUDIO_L','AUDIO_R','SPK_L+','SPK_L-','SPK_R+','SPK_R-'];
const out = {};
for (const k of keys) out[k] = map[k] || [];
return out;
