const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,400));
const M=39.3700787;
const all=await eda.pcb_PrimitiveObject.getAll();
const olds=all.filter(o=>/^a\d\d\.png$/.test(o.fileName||''));
const ids=olds.map(o=>o.primitiveId);
let del='n/a';
if(ids.length){ try{ del=JSON.stringify(await eda.pcb_PrimitiveObject.delete(ids)).slice(0,80); }catch(e){ del='ERR '+String(e).slice(0,120); } }
await new Promise(r=>setTimeout(r,500));
const sv=await eda.pcb_Document.save();
const rest=(await eda.pcb_PrimitiveObject.getAll()).map(o=>({id:o.primitiveId,L:o.layer,fn:(o.fileName||'').slice(0,22),x:+(o.topLeftX/M).toFixed(1),y:+(o.topLeftY/M).toFixed(1),w:+(o.width/M).toFixed(1)}));
return {removed:ids.length, del, sv, rest};
