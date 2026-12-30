const lines = await eda.pcb_PrimitiveLine.getAll();
const log=[];
const PWR = {'BAT_NEG':20, 'D_SW':20, 'VBAT':20, 'VBAT_PROT':20, 'VSYS':20};
const SPK = {'SPK_L+':16,'SPK_L-':16,'SPK_R+':16,'SPK_R-':16};
let n=0;
for (const l of lines) {
  const target = PWR[l.net] || SPK[l.net];
  if (!target) continue;
  if (l.lineWidth >= target-0.1) continue;
  try { await eda.pcb_PrimitiveLine.modify(l.primitiveId, { lineWidth: target }); n++;
        log.push(l.net+' '+Math.round(l.lineWidth)+'->'+target); }
  catch(e){ log.push('FAIL '+l.net+' '+e.message); }
}
try { await eda.pcb_Document.save(); log.push('SAVED'); } catch(e){ log.push('save ERR '+e.message); }
await new Promise(r=>setTimeout(r,2500));
const after = await eda.pcb_PrimitiveLine.getAll();
const stat={}; for (const l of after){const k=l.net||'(NC)';(stat[k]=stat[k]||[]).push(Math.round(l.lineWidth*10)/10);}
const w={}; for (const k of Object.keys(stat)) w[k]=[...new Set(stat[k])].sort((a,b)=>a-b);
return { changed:n, log, w, nLine:after.length };
