const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const out={};
function list(o){ const s=new Set(); let p=o,n=0; while(p&&n<6){ for(const k of Object.getOwnPropertyNames(p)) s.add(k); p=Object.getPrototypeOf(p); n++; } return [...s].filter(k=>k!=='constructor'&&!['hasOwnProperty','isPrototypeOf','propertyIsEnumerable','toString','valueOf','toLocaleString'].includes(k)); }
try{ out.m= list(eda.sch_PrimitiveComponent); }catch(e){ out.m='ERR'; }
const cs=await eda.sch_PrimitiveComponent.getAll();
out.n=cs.length;
out.ds=cs.map(c=>c.designator).sort();
for(const d of ['C4','C3','C24']){
  const c=cs.find(x=>x.designator===d);
  if(c){
    const o={}; for(const k of Object.keys(c)) o[k]=typeof c[k]==='object'?JSON.stringify(c[k]).slice(0,400):String(c[k]).slice(0,100);
    out[d]=o;
    try{ const pins=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); out[d+'_pins']=pins.map(p=>({n:p.padNumber??p.pinNumber,x:p.x,y:p.y,net:p.net||'',name:p.name||p.pinName||'',id:p.primitiveId})); }catch(e){ out[d+'_pinsErr']=String(e).slice(0,100); }
  }
}
return out;
