const a=__CLI__.args||{};
const PCB='5a0ce3175f7b723a', M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,800));
try{ await eda.dmt_EditorControl.zoomToRegion(a.x1*M,a.x2*M,a.y2*M,a.y1*M); }catch(e){}
await new Promise(r=>setTimeout(r,1500));
let out={};
try{
  const blob=await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  const buf=new Uint8Array(await blob.arrayBuffer());
  let bin=''; const chunk=0x8000;
  for(let i=0;i<buf.length;i+=chunk){ bin+=String.fromCharCode.apply(null,buf.subarray(i,i+chunk)); }
  out.b64=btoa(bin); out.size=blob.size;
}catch(e){ out.err=String(e).slice(0,300); }
return out;
