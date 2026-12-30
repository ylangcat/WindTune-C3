await eda.pcb_Layer.setLayerVisible(4, true);
await new Promise(r=>setTimeout(r,300));
await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',20000);
await new Promise(r=>setTimeout(r,500));
await eda.dmt_EditorControl.zoomTo(50*39.3700787, 35*39.3700787, 10);
await new Promise(r=>setTimeout(r,1500));
await eda.dmt_EditorControl.zoomToAllPrimitives();
await new Promise(r=>setTimeout(r,2500));
const blob=await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
const buf=new Uint8Array(await blob.arrayBuffer());
let bin=''; const chunk=0x8000;
for(let i=0;i<buf.length;i+=chunk){ bin+=String.fromCharCode.apply(null,buf.subarray(i,i+chunk)); }
return {b64:btoa(bin),size:blob.size};
