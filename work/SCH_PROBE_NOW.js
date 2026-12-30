const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1000));
const w=await eda.sch_PrimitiveWire.getAll();
const wires=w.filter(x=>{const l=x.line||[]; for(let i=0;i<l.length;i+=2){ if(l[i]>=405&&l[i]<=460&&l[i+1]>=640&&l[i+1]<=720) return true;} return false;}).map(x=>({id:x.primitiveId,net:x.net||'',line:x.line}));
const at=await eda.sch_PrimitiveAttribute.getAll();
const attrs=at.filter(a=>a.x>=405&&a.x<=470&&a.y>=640&&a.y<=720).map(a=>({id:a.primitiveId,k:a.key,v:String(a.value||'').slice(0,20),x:a.x,y:a.y,net:a.net||'',pid:a.parentPrimitiveId||null}));
return {wires,attrs};
