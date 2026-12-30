await new Promise(r=>setTimeout(r,500));
const blob=await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
const buf=new Uint8Array(await blob.arrayBuffer());
let bin=''; const chunk=0x8000;
for(let i=0;i<buf.length;i+=chunk){ bin+=String.fromCharCode.apply(null,buf.subarray(i,i+chunk)); }
return {b64:btoa(bin),size:blob.size};
