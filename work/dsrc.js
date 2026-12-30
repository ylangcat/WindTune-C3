const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
try { await eda.sch_Document.waitForAllDocsConsistent(); } catch(e){}
const id = { projectId:'23074723ea554aabb43ab1604ec1d120', schematicName:'FM主板原理图_主图', pageName:'P1' };
let r=null, err=null;
try { r = await eda.sch_SourceDrc.check(id); } catch(e){ err = e.message; }
const summary = {};
if (r && r.violations) {
  for (const v of r.violations) { const k = v.rule || v.checkType || v.type || '?'; summary[k]=(summary[k]||0)+1; }
}
return { err, keys: r?Object.keys(r):null, total: r && (r.violations?r.violations.length:r.totalCount), summary,
         sample: r && r.violations ? r.violations.slice(0,3) : null };
