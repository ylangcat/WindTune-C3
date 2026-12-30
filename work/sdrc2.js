const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(()=>{});
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const args = { projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' };
let errs = null, e = null;
try { errs = await eda.sch_Drc.check(true, false, true); } catch(x) { e = String(x).slice(0,300); }
// 兼容参数顺序不同的情况
if (e) { try { errs = await eda.sch_Drc.check({ strict:true, userInterface:false, includeVerboseError:true, ...args }); e=null; } catch(x){ e2=String(x).slice(0,300); } }
if (!Array.isArray(errs)) return { notArray:true, errs, e };
const byType = {};
for (const x of errs) byType[x.type] = (byType[x.type]||0)+1;
return { total: errs.length, byType, sample: errs.slice(0,40).map(x=>({type:x.type, msg:(x.message||x.explanation||'').slice(0,140), ref:(x.designator||x.net||x.objectName||'')})) };
