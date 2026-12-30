const log=[]; const out={};
try{ const ps=await eda.pcb_PrimitivePoured.getAll(); out.n=ps.length;
  if(ps.length){ const k=Object.keys(ps[0]); out.keys=k;
    out.sample=ps.slice(0,2).map(p=>{ const o={}; for(const kk of k){ const v=p[kk]; o[kk]=(v&&typeof v==='object')?JSON.stringify(v).slice(0,200):v; } return o; });
    out.byLayer={}; for(const p of ps){ out.byLayer[p.layer]=(out.byLayer[p.layer]||0)+1; }
  }
}catch(e){ out.err=String(e).slice(0,200); }
return out;
