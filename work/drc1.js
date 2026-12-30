const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
let gate = null, gateErr = null;
try { gate = await eda.pcb_Drc.check(false, false, false); } catch(e) { gateErr = String(e).slice(0,200); }
let res = null, resErr = null;
try { res = await eda.pcb_Drc.checkDetailed({}); } catch(e) { resErr = String(e).slice(0,400); }
const out = { gate, gateErr, resErr };
if (res) {
  out.state = res.state; out.total = res.totalCount; out.failedItems = res.failedItems;
  out.groups = res.groups;
  out.violations = (res.violations||[]).slice(0,80).map(v=>({
    rule:v.ruleName, type:v.errorType, obj1:v.obj1, obj2:v.obj2,
    minDist:v.minDistance, clr:v.clearance, pos:v.position
  }));
}
return out;
