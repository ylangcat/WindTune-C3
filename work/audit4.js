const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
for (let k=0;k<3;k++){
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(()=>{});
  await new Promise(r=>setTimeout(r,1200));
  const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
  if (t.length > 100) return { len:t.length, head:t.slice(0,800) };
}
const t2 = String(await eda.sch_Netlist.getNetlist('Protel2'));
return { len:t2.length, raw:t2.slice(0,400) };
