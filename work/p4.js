const PAGE = 'e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE, 30000);
await new Promise(r=>setTimeout(r,700));
const targets = [[676,1060],[676,1050],[824,1050],[800,1060]];
const res = {};
const classes = ['sch_PrimitiveText','sch_PrimitiveObject','sch_PrimitiveAttribute','sch_PrimitivePin'];
for (const cn of classes) {
  try {
    const arr = await eda[cn].getAll();
    if (!Array.isArray(arr)) { res[cn]='notArray'; continue; }
    const hits = arr.filter(a=>typeof a.x==='number' && targets.some(([tx,ty])=>Math.abs(a.x-tx)<4&&Math.abs(a.y-ty)<4));
    res[cn] = { total: arr.length, hits: hits.map(h=>({ id:h.primitiveId, t:h.primitiveType, key:h.key, value:h.value, text:h.text, net:h.net, x:h.x, y:h.y })) };
  } catch(e) { res[cn] = 'ERR:'+String(e).slice(0,60); }
}
return res;
