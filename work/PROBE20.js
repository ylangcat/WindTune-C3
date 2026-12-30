const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const U=39.3700787;
let out={};
try{ const d=await eda.pcb_Drc.checkDetailed({}); out.drc=d.totalCount; }catch(e){ out.drcErr=String(e).slice(0,200); }
try{ const ss=await eda.pcb_PrimitiveString.getAll(); out.strs=(ss||[]).length; }catch(e){ out.strErr=String(e).slice(0,200); }
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); out.comps=(cs||[]).length; }catch(e){ out.compErr=String(e).slice(0,200); }
try{ const imgs=await eda.pcb_PrimitiveImage.getAll(); out.imgs=(imgs||[]).map(i=>({id:i.primitiveId,L:i.layer,x:+(i.x/U).toFixed(2),y:+(i.y/U).toFixed(2),w:+(i.width/U).toFixed(2),h:+(i.height/U).toFixed(2),rot:i.rotation})); }catch(e){ out.imgErr=String(e).slice(0,200); }
return out;
