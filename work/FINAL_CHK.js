const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const objs=await eda.pcb_PrimitiveObject.getAll();
const art=objs.filter(o=>/^a\d\d\.png$/.test(o.fileName||''));
const ss=await eda.pcb_PrimitiveString.getAll();
const drc=await eda.pcb_Drc.checkDetailed({includeGroups:true});
const groups=(drc.groups||[]).map(g=>({n:g.name,c:g.count}));
const sv=await eda.pcb_Document.save();
return {artCount:art.length,
 top:art.filter(o=>o.layer===3).length, bot:art.filter(o=>o.layer===4).length,
 artList:art.map(o=>({L:o.layer,fn:o.fileName,x:+(o.topLeftX/M).toFixed(2),yt:+(o.topLeftY/M).toFixed(2),w:+(o.width/M).toFixed(2),mir:o.mirror})),
 strCount:ss.length, drcTotal:drc.totalCount, groups, sv};
