const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const ds=cs.map(c=>c.designator).sort();
return {n:cs.length, c26:cs.filter(c=>c.designator==='C26').map(c=>({x:c.x,y:c.y,uid:c.uniqueId,addIntoPcb:c.addIntoPcb})), dups:ds.filter((d,i)=>ds.indexOf(d)!==i), last:ds.slice(-8)};
