let r=null, err=null;
try{ r=await eda.pcb_Drc.checkDetailed({}); }catch(e){ err=String(e).slice(0,200); }
if(!r) return {err};
const keys=Object.keys(r);
const slim={keys};
for(const k of keys){ const v=r[k]; if(v==null||typeof v!=='object') slim[k]=v; else if(Array.isArray(v)) slim[k]='arr len '+v.length+' first='+JSON.stringify(v.slice(0,2)).slice(0,400); else slim[k]=JSON.stringify(v).slice(0,400); }
return slim;
