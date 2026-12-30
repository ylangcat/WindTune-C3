const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, mm = v => v*M;
const tryIt = async (label, fn) => { try { const r = await fn(); return [label, 'ok', typeof r]; } catch(e) { return [label, String(e).slice(0,100)]; } };
const out = [];
out.push(await tryIt('positional', () => eda.pcb_PrimitiveLine.create('BAT_NEG', 2, mm(7.62), mm(38.10), mm(7.62), mm(44.25), 20)));
return out;
