const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const pts=[[84.0,47.0],[80.5,32.5],[86.0,31.5],[98.0,51.0],[73.0,20.5],[52.5,58.5],[52.5,39.5],[2.0,5.0],[2.0,43.0],[28.0,68.0],[40.0,2.0],[61.5,2.0],[97.5,2.0],[20.0,31.0]];
const before=(await eda.pcb_PrimitiveVia.getAll()).filter(v=>v.net==='GND');
const beforeIds=before.map(v=>v.primitiveId);
const log=[]; const ids=[];
for(const [x,y] of pts){
  try{
    const v=await eda.pcb_PrimitiveVia.create('GND', x*M, y*M, 12, 24);
    ids.push(v.getState_PrimitiveId());
    log.push('OK ('+x+','+y+') '+v.getState_PrimitiveId());
  }catch(e){ log.push('ERR ('+x+','+y+') '+String(e).slice(0,140)); }
}
await new Promise(r=>setTimeout(r,600));
let rb=null, rbe=null;
try{ rb=(await eda.pcb_PrimitivePour.rebuildAllCopperRegions()).length; }catch(e){ rbe=String(e).slice(0,160); }
await new Promise(r=>setTimeout(r,1500));
let sv=null; try{ sv=await eda.pcb_Document.save(); }catch(e){ sv='ERR '+String(e).slice(0,120); }
await new Promise(r=>setTimeout(r,800));
const after=(await eda.pcb_PrimitiveVia.getAll()).filter(v=>v.net==='GND').map(v=>({id:v.primitiveId,x:+(v.x/M).toFixed(2),y:+(v.y/M).toFixed(2),d:+(v.diameter/M).toFixed(2),hole:+(v.holeDiameter/M).toFixed(2)}));
const drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
const groups=(drc.groups||[]).map(g=>({n:g.name,c:g.count}));
const viol=(drc.violations||[]).slice(0,8).map(v=>({rule:v.ruleName,type:v.errorType,pos:v.position,obj1:v.obj1,obj2:v.obj2}));
return {log, newIds:ids.length, rebuilt:rb, rebuildErr:rbe, saved:sv, gndCount:after.length, gndVias:after, drcTotal:drc.totalCount, groups, viol};
