const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const U=39.3700787;
let out={};
const vias=(await eda.pcb_PrimitiveVia.getAll())||[];
const vmap={}; for(const v of vias) vmap[String(v.primitiveId)]={x:+(v.x/U).toFixed(2),y:+(v.y/U).toFixed(2),net:v.net};
const s=(x)=>{ try{ if(x===undefined||x===null) return null; if(typeof x==='string') return x; if(typeof x==='object'){ if(x.primitiveId) return String(x.primitiveId); return Object.keys(x).slice(0,8).join(','); } return String(x); }catch(e){ return 'ERR'; } };
let list=[];
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.total=d.totalCount;
 for(const v of (d.violations||[])){
   const pos=v.position?{x:+(v.position.x/U).toFixed(2),y:+(v.position.y/U).toFixed(2)}:null;
   const o1=s(v.obj1), o2=s(v.obj2);
   list.push({rule:v.ruleName,type:v.errorType,pos,t1:v.obj1Type,t2:v.obj2Type,o1,o2,min:v.minDistance,clr:v.clearance,m1:vmap[o1]||null,m2:vmap[o2]||null});
 }
 out.v=list;
}catch(e){ out.e=String(e).slice(0,300); }
return out;
