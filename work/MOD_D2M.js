const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const strs=(await eda.pcb_PrimitiveString.getAll())||[];
let target=null;
for(const s of strs){ const x=s.x/U,y=s.y/U; if(s.text==='-' && Math.abs(x-90.42)<0.08 && Math.abs(y-60.07)<0.08){ target=s.primitiveId; } }
let r=null,e=null;
if(target){ try{ r=await eda.pcb_PrimitiveString.modify(target,{x:89.95*U,y:60.2*U,fontSize:0.7*U,lineWidth:0.14*U}); }catch(ex){ e=String(ex).slice(0,200);} } else e='target not found';
await new Promise(r=>setTimeout(r,600));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(ex){ sav='ERR '+String(ex).slice(0,100); }
const all=(await eda.pcb_PrimitiveString.getAll())||[];
const s2=all.filter(s=>s.text==='-' && s.y/U>50).map(s=>({id:s.primitiveId,x:+(s.x/U).toFixed(2),y:+(s.y/U).toFixed(2),fs:+(s.fontSize/U).toFixed(2),lw:+(s.lineWidth/U).toFixed(2)}));
return {target,r:r?String(r).slice(0,80):null,e,sav,s2,n:all.length};
