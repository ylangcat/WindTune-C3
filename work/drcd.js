const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
let res=null, err=null;
try { res = await eda.pcb_Drc.checkDetailed({}); } catch(e){ err=String(e).slice(0,200); }
if (!res) return { err };
return { state:res.state, total:res.totalCount, failed:res.failedItems,
  v:(res.violations||[]).slice(0,20).map(x=>({rule:x.ruleName, type:x.errorType, o1:x.obj1, o2:x.obj2, minDist:x.minDistance, clr:x.clearance, pos:x.position})) };
