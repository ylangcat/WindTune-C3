const U=39.3700787;
let out={};
const vias=(await eda.pcb_PrimitiveVia.getAll())||[];
const vmap={}; for(const v of vias) vmap[v.primitiveId]={x:+(v.x/U).toFixed(2),y:+(v.y/U).toFixed(2),net:v.net,id:v.primitiveId};
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.total=d.totalCount;
 out.v=(d.violations||[]).map(v=>({
   rule:v.ruleName,type:v.errorType,layers:v.layerIds,
   pos:v.position?{x:+(v.position.x/U).toFixed(2),y:+(v.position.y/U).toFixed(2)}:null,
   o1:typeof v.obj1==='string'?v.obj1:JSON.stringify(v.obj1).slice(0,40),
   o2:typeof v.obj2==='string'?v.obj2:JSON.stringify(v.obj2).slice(0,40),
   t1:v.obj1Type,t2:v.obj2Type,min:v.minDistance,clr:+(+v.clearance).toFixed(2)
 }));
}catch(e){ out.e=String(e).slice(0,300); }
out.viaMatch={}; for(const v of (out.v||[])){ if(v.o2&&vmap[v.o2]) out.viaMatch[v.o2]=vmap[v.o2]; if(v.o1&&vmap[v.o1]) out.viaMatch[v.o1]=vmap[v.o1]; }
return out;
