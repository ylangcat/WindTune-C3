const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,1200));
try{ await eda.dmt_EditorControl.zoomToAllPrimitives(); }catch(e){}
await new Promise(r=>setTimeout(r,1200));
let out={};
try{
  const blob=await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  if(!blob){ out.err='no blob'; }
  else{
    out.type=blob.type; out.size=blob.size;
    const buf=new Uint8Array(await blob.arrayBuffer());
    let bin=''; const chunk=0x8000;
    for(let i=0;i<buf.length;i+=chunk){ bin+=String.fromCharCode.apply(null,buf.subarray(i,i+chunk)); }
    out.b64=btoa(bin);
  }
}catch(e){ out.err=String(e).slice(0,300); }
return out;
