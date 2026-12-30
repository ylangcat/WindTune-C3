const a=__CLI__.args||{}; const M=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
let r=null,e=null;
try{ r=await eda.dmt_EditorControl.zoomTo(a.x*M, a.y*M, a.scale); }catch(ex){ e=String(ex).slice(0,200); }
await new Promise(r=>setTimeout(r,500));
return {r,e,a};
