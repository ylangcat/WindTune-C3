const names = Object.keys(eda).filter(k=>/^pcb_/.test(k)).sort();
const out = {};
for (const n of names) { try { const o = eda[n]; out[n] = typeof o === 'object' ? Object.keys(o).slice(0,60) : typeof o; } catch(e){} }
return out;
