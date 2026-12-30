const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const at = await eda.sch_PrimitiveAttribute.getAll();
const near = at.filter(a=>Math.abs(a.x-676)<3 && (Math.abs(a.y-1060)<3||Math.abs(a.y-1050)<3) || Math.abs(a.x-824)<3 && Math.abs(a.y-1050)<3);
return { keys: Object.keys(at[0]||{}), found: near.map(a=>JSON.parse(JSON.stringify(a))) };
