const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
const at = await eda.sch_PrimitiveAttribute.getAll();
const near = at.filter(a => (Math.abs(a.x-400)<6 && Math.abs(a.y-1130)<6) || (Math.abs(a.x-600)<6 && Math.abs(a.y-960)<6));
return { total: at.length, sampleKeys: Object.keys(at[0]||{}), near: near.map(a=>({id:a.primitiveId, t:a.primitiveType, net:a.net, x:a.x, y:a.y, key:a.key, val:a.value})) };
