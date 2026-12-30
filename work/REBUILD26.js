const out={};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
let pours=await eda.pcb_PrimitivePour.getAll()||[];
out.pours=pours.map(p=>({id:p.primitiveId,net:p.net,L:p.layer,keys:Object.keys(p).slice(0,40)}));
try{ const r=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.rebuilt=r===undefined?true:JSON.stringify(r).slice(0,300); }catch(e){ out.rbErr=String(e).slice(0,300); }
await new Promise(r=>setTimeout(r,500));
try{ await eda.pcb_Document.save(); out.saved=true; }catch(e){ out.saveErr=String(e).slice(0,200); }
let pr=await eda.pcb_PrimitivePoured.getAll()||[];
out.poured=pr.map(p=>{ let n=0; try{ n=(p.complexPolygon&&p.complexPolygon.polygon&&p.complexPolygon.polygon.length)||0; }catch(e){} return {id:p.primitiveId,net:p.net,L:p.layer,n}; });
if(out.poured.length && !out.poured[0].n) out.pouredRaw=JSON.stringify(pr[0]).slice(0,500);
return out;
