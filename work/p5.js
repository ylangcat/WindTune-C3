const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const at = await eda.sch_PrimitiveAttribute.getAll();
const keys = {};
for (const a of at) keys[a.key] = (keys[a.key]||0)+1;
const hits = at.filter(a=>String(a.value||'').toUpperCase().includes('RGB') || String(a.key||'').toUpperCase().includes('NET') || String(a.value||'').toUpperCase()==='GND').slice(0,15)
  .map(a=>({id:a.primitiveId,key:a.key,value:a.value,x:a.x,y:a.y,parent:a.parentPrimitiveId}));
return { keys, hits };
