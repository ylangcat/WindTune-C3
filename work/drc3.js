let out={}; try{ const d=await eda.pcb_Drc.checkDetailed({}); out.total=d.totalCount;
 out.v=(d.violations||[]).map(v=>{ const pick=(p)=>{ if(!p) return null; const o={}; for(const k in p){ if(typeof p[k]!=='object') o[k]=p[k]; } o.x=p.x!==undefined?+(p.x/39.3700787).toFixed(2):undefined; o.y=p.y!==undefined?+(p.y/39.3700787).toFixed(2):undefined; return o; };
   return {rule:v.ruleName,type:v.errorType,layer:v.layerIds,pos:v.position?{x:+(v.position.x/39.3700787).toFixed(2),y:+(v.position.y/39.3700787).toFixed(2)}:null,o1:pick(v.obj1)||v.obj1Type,o2:pick(v.obj2)||v.obj2Type,min:v.minDistance,clr:v.clearance}; });
}catch(e){ out.e=String(e).slice(0,200); }
return out;
