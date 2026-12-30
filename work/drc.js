const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(()=>{});
const proj = await eda.dmt_Project.getCurrentProjectInfo();
let r = null, e = null;
try {
  r = await eda.sch_SourceDrc.check({ projectId: proj.uuid, schematicName: 'FM主板原理图_主图', pageName: 'P1' });
} catch(err) { e = String(err); }
return { r, e };
