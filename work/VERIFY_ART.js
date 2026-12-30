const PCB='5a0ce3175f7b723a'; const M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const objs=await eda.pcb_PrimitiveObject.getAll();
const list=objs.map(o=>({id:o.primitiveId||o.getState_PrimitiveId(),L:o.layer!==undefined?o.layer:o.getState_Layer(),
 x:+(o.topLeftX/M).toFixed(2),ytop:+(o.topLeftY/M).toFixed(2),w:+(o.width/M).toFixed(2),h:+(o.height/M).toFixed(2),
 mir:o.mirror, rot:o.rotation, fn:o.fileName}));
let drc=null; try{ drc=await eda.pcb_Drc.checkDetailed({includeGroups:false}); }catch(e){ drc='ERR '+String(e).slice(0,120); }
let dsum=null;
if(drc&&drc.errors){ dsum=drc.errors.map(e=>({type:e.type||e.errorType,msg:(e.message||e.title||'').slice(0,60)})); }
const sv=await eda.pcb_Document.save();
return {count:list.length, list, dsum, sv};
