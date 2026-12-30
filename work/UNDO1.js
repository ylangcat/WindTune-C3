const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
let r=null,e=null;
try{ r=await eda.pcb_Document.undoLastCommandGroup(); }catch(ex){ e=String(ex).slice(0,200); }
await new Promise(r=>setTimeout(r,800));
const all=await eda.pcb_PrimitiveObject.getAll();
const art=all.filter(o=>/^a\d\d\.png$/.test(o.fileName||''));
const ss=await eda.pcb_PrimitiveString.getAll();
return {r:(typeof r==='object')?JSON.stringify(r).slice(0,120):r, e, nArt:art.length,
 ids:art.map(o=>o.primitiveId.slice(0,6)+':'+o.fileName+':'+o.layer+':'+(o.topLeftX/M).toFixed(1)+','+(o.topLeftY/M).toFixed(1)+':'+(o.width/M).toFixed(1)), nStr:ss.length};
