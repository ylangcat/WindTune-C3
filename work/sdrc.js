const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(()=>{});
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const out = {};
try { out.r = await eda.sch_Drc.check({ projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' }); } catch(e) { out.e = String(e).slice(0,300); }
return out;
