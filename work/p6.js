const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const at = await eda.sch_PrimitiveAttribute.getAll();
const types = {};
for (const a of at) types[a.primitiveType] = (types[a.primitiveType]||0)+1;
const others = at.filter(a=>a.primitiveType && a.primitiveType!=='Attribute').slice(0,10)
  .map(a=>({t:a.primitiveType, id:a.primitiveId, net:a.net, key:a.key, value:a.value, x:a.x, y:a.y}));
const withNet = at.filter(a=>a.net).length;
return { types, withNet, others };
