const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
// remove temporary diagnostic objects
try{ await eda.pcb_PrimitiveObject.delete(['3eabbec7c9fae380','ecfc90577838f5b5']); }catch(e){}
await new Promise(r=>setTimeout(r,300));
// restore flags: top sticker T4 back to mirror=false; bottom B1 back to mirror=true
await eda.pcb_PrimitiveObject.modify('ae135891bd990594', {mirror:false});
await eda.pcb_PrimitiveObject.modify('385cf19102d47bad', {mirror:true});
// restore layer visibility
await eda.pcb_Layer.setLayerVisible();
await new Promise(r=>setTimeout(r,400));
const all=await eda.pcb_PrimitiveObject.getAll();
const out=all.map(o=>({id:o.primitiveId,L:o.layer,fn:o.fileName,mir:o.mirror,x:+(o.topLeftX/39.3700787).toFixed(2),ytop:+(o.topLeftY/39.3700787).toFixed(2),w:+(o.width/39.3700787).toFixed(2)}));
const layers=await eda.pcb_Layer.getAllLayers();
const sv=await eda.pcb_Document.save();
return {count:out.length, out, vis: layers.filter(l=>[1,2,3,4,11,12].includes(l.id)).map(l=>({id:l.id,st:l.layerStatus})), sv};
