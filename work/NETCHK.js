const out={};
try{ const ns=await eda.pcb_Net.getAllNets(); out.n=ns.length;
  out.sample=ns.slice(0,3).map(n=>{const o={}; for(const k of Object.keys(n)){ const v=n[k]; o[k]=(typeof v==='object')?JSON.stringify(v).slice(0,80):String(v).slice(0,60);} return o;});
  out.names=ns.map(n=>n.name||n.net||'?');
}catch(e){ out.err=String(e).slice(0,200); }
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.drc={total:d.totalCount, cnt: (()=>{const c={}; for(const v of (d.violations||[])) c[v.errorType]=(c[v.errorType]||0)+1; return c;})(), viol:(d.violations||[]).map(v=>({t:v.errorType,x:v.position&&v.position.x,y:v.position&&v.position.y,a:v.obj1Type,b:v.obj2Type}))}; }catch(e){ out.drcErr=String(e).slice(0,200); }
return out;
