const U=39.3700787;
let out={}; try{ const d=await eda.pcb_Drc.checkDetailed({}); out.total=d.totalCount;
 out.v=(d.violations||[]).map(v=>{ const o={}; for(const k of ['ruleName','errorType','layer','layerName','ruleType']) if(v[k]!==undefined) o[k]=v[k];
   const pick=(p)=>{ const q={}; for(const k in p){ if(typeof p[k]!=='object') q[k]=p[k]; else if(k==='x'||k==='y') q[k]=p[k]; } const x=p.x!==undefined?+(p.x/U).toFixed(2):undefined; return {x,y:p.y!==undefined?+(p.y/U).toFixed(2):undefined,keys:Object.keys(p).slice(0,12)}; };
   if(v.primitive1) o.p1=pick(v.primitive1); if(v.primitive2) o.p2=pick(v.primitive2);
   if(!o.p1){ const s=JSON.stringify(v); o.raw=s.slice(0,300); }
   return o; }).slice(0,12);
}catch(e){ out.e=String(e).slice(0,200); }
return out;
