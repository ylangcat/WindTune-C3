const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,200));
let r=null,e=null;
try{ r=await eda.pcb_PrimitiveString.modify('71cac32abb540fac',{x:31.9*U}); }catch(ex){ e=String(ex).slice(0,150); }
await new Promise(r=>setTimeout(r,500));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(ex){ sav='ERR '+String(ex).slice(0,100); }
const s=(await eda.pcb_PrimitiveString.getAll()).find(x=>x.primitiveId==='71cac32abb540fac');
let drc={}; try{ const d=await eda.pcb_Drc.checkDetailed({}); drc={total:d.totalCount, items:(d.violations||[]).map(v=>v.ruleName+'/'+v.errorType).slice(0,6)}; }catch(ex){ drc.err=String(ex).slice(0,150); }
const imgs=await eda.pcb_PrimitiveImage.getAll();
return {e,sav,s:s?{x:+(s.x/U).toFixed(2),y:+(s.y/U).toFixed(2),fs:+(s.fontSize/U).toFixed(2),lw:+(s.lineWidth/U).toFixed(2)}:null,drc,imgs:(imgs||[]).map(i=>i.layer+':'+i.primitiveId)};
