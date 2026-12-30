const SCH='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(SCH);
await eda.dmt_EditorControl.waitForDocumentReady(SCH,30000);
await new Promise(r=>setTimeout(r,600));
const t=String(await eda.sch_Netlist.getNetlist('Protel2'));
return {len:t.length, txt:t.slice(0,4000)};
