const out={};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
try{
  const r=await eda.pcb_Drc.checkDetailed({includeGroups:false});
  const arr=r.results||r.items||r.violations||r.list||[];
  out.total=r.totalCount; out.state=r.state;
  out.items=arr.map(v=>({r:v.ruleName,e:v.errorType,l:v.layerIds,o1:v.obj1Type,o2:v.obj2Type,x:Math.round(v.position.x),y:Math.round(v.position.y),c:v.clearance,m:v.minDistance!==undefined?+Number(v.minDistance).toFixed(2):null,i1:v.obj1,i2:v.obj2}));
}catch(e){ out.err=String(e).slice(0,300); }
return out;
