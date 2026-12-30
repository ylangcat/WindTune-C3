const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const comps=cs.map(c=>({d:c.designator,x:c.x,y:c.y,rot:c.rotation,mirror:c.mirror,name:c.name}));
const out={comps:comps.sort((a,b)=>a.y-b.y||a.x-b.x)};
const pins={};
for(const d of ['C4','C24','C3']){
  const c=cs.find(x=>x.designator===d);
  try{ const ps=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
    pins[d]={x:c.x,y:c.y,rot:c.rotation,pins:ps.map(p=>({n:p.pinNumber,number:p.number,name:p.pinName,x:p.x,y:p.y}))};
  }catch(e){ pins[d]={err:String(e)}; }
}
out.pins=pins;
const ws=await eda.sch_PrimitiveWire.getAll();
out.wiresNear=ws.filter(w=>{const l=w.line||[];for(let i=0;i<l.length;i+=2){if(l[i]>760&&l[i]<1060&&l[i+1]>500&&l[i+1]<1020)return true;}return false;}).map(w=>({id:w.primitiveId,net:w.net,line:w.line})).slice(0,30);
const attrs=await eda.sch_PrimitiveAttribute.getAll();
out.attrsNear=attrs.filter(a=>a.x>760&&a.x<1080&&a.y>500&&a.y<1020).map(a=>({key:a.key,val:String(a.value||'').slice(0,40),x:a.x,y:a.y,pid:a.parentPrimitiveId||''})).slice(0,40);
return out;
