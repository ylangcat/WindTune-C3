const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const out={};
const cs=await eda.sch_PrimitiveComponent.getAll();
const u1=cs.find(c=>c.designator==='U1' && c.x<800) || cs.find(c=>c.designator==='U1');
out.u1=u1&&{id:u1.primitiveId,x:u1.x,y:u1.y};
let pins=[];
try{ pins=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(u1.primitiveId); }catch(e){ out.perr=String(e).slice(0,150); }
out.pins=(pins||[]).map(p=>({n:p.pinNumber,nm:p.pinName,x:p.x,y:p.y})).sort((a,b)=>+a.n-+b.n);
const ws=await eda.sch_PrimitiveWire.getAll();
out.wires=(ws||[]).filter(w=>{const l=w.line||[]; for(let i=0;i<l.length;i+=2){ if(l[i]>=410&&l[i]<=460&&l[i+1]>=650&&l[i+1]<=710) return true; } return false;}).map(w=>({id:w.primitiveId,net:w.net||'',line:w.line}));
const at=await eda.sch_PrimitiveAttribute.getAll();
out.labels=(at||[]).filter(a=>a.x>=405&&a.x<=480&&a.y>=650&&a.y<=710).map(a=>({k:a.key,v:String(a.value||''),x:a.x,y:a.y,net:a.net||''}));
return out;
