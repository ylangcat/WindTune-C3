const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const c = await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(e=>String(e));
const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const blocks = i>=0 ? t.slice(i).split('(\r\n').filter(b=>b.trim() && !b.includes('DESIGNATOR')) : [];
return { c, len:t.length, nets: blocks.map(b=>b.replace(/\s+/g,' ').trim()) };
