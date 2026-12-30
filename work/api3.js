const out={};
for(const k of Object.keys(eda).filter(k=>/^pcb_/.test(k)).sort()){
  try{ out[k]=Object.keys(eda[k]).slice(0,20); }catch(e){ out[k]=String(e).slice(0,60); }
}
return Object.keys(out).filter(k=>/Hole|Drill|Mount|Pad|Via|Region|Pour/i.test(k));
