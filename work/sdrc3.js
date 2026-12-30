const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(()=>{});
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const errs = await eda.sch_Drc.check(true, false, true);
const errObjs = errs.filter(x=>x.type!=='warn');
const warnByKey = {};
for (const x of errs) { if (x.type==='warn') { const k = x.ruleName||x.code||x.drcRule||x.key||'?'; warnByKey[k]=(warnByKey[k]||0)+1; } }
return {
  errCount: errObjs.length,
  errs: errObjs.slice(0,5),
  errKeys: Object.keys(errObjs[0]||{}),
  warnByKey,
  warnSample: errs.filter(x=>x.type==='warn').slice(0,3)
};
