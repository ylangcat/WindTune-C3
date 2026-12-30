const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1200));
const w=await eda.sch_PrimitiveWire.getAll();
const near=(x0,x1,y0,y1)=>w.filter(x=>{const l=x.line||[]; let xs=[],ys=[]; for(let i=0;i<l.length;i+=2){xs.push(l[i]);ys.push(l[i+1]);} return Math.max(...xs)>=x0&&Math.min(...xs)<=x1&&Math.max(...ys)>=y0&&Math.min(...ys)<=y1;}).map(x=>({id:x.primitiveId,net:x.net||'',line:x.line}));
const comps=await eda.sch_PrimitiveComponent.getAll();
const pins={};
for(const d of ['J1','U5','C25','U6','SW1','C22']){
  const c=comps.find(x=>x.designator===d); if(!c) continue;
  try{ const ps=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); pins[d]=ps.map(p=>({n:p.padNumber??p.pinNumber??p.number,x:p.x,y:p.y,net:p.net||'',name:p.name||p.pinName||''})); }catch(e){ pins[d]='ERR '+String(e).slice(0,80); }
}
return {j1:near(30,200,720,830), u5:near(30,200,620,720), c25:near(1100,1260,560,760), pins};
