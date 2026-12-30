const a=__CLI__.args||{};
const PCB='5a0ce3175f7b723a', M=39.3700787;
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
let out={a};
try{ out.r=await eda.dmt_EditorControl.zoomToRegion(a.x1*M,a.x2*M,a.y2*M,a.y1*M); }catch(e){ out.e=String(e).slice(0,200); }
await new Promise(r=>setTimeout(r,2000));
try{ const b=await eda.dmt_EditorControl.getCurrentRenderedAreaImage(); out.size=b?b.size:null; }catch(e){ out.e2=String(e); }
return out;
