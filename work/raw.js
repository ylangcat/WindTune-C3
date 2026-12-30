const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
try { await eda.sch_Document.waitForAllDocsConsistent(); } catch(e){}
let t='';
for (let i=0;i<4;i++){ t = String(await eda.sch_Netlist.getNetlist('Protel2')); if (t.length>50) break; await new Promise(r=>setTimeout(r,1200)); }
let drc=null, err=null;
try { drc = await eda.sch_Drc.check(false); } catch(e){ err = e.message; }
return { raw: t, drc, err };
