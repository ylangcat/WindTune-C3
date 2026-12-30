const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,800));
const cs=await eda.sch_PrimitiveComponent.getAll();
const comps=cs.map(c=>({d:c.designator,x:c.x,y:c.y,rot:c.rotation}));
const ws=await eda.sch_PrimitiveWire.getAll();
let xs=[],ys=[];
for(const w of ws){ const l=w.line||[]; for(let i=0;i<l.length;i+=2){ xs.push(l[i]); ys.push(l[i+1]); } }
const wires={n:ws.length,xmin:Math.min(...xs),xmax:Math.max(...xs),ymin:Math.min(...ys),ymax:Math.max(...ys)};
const attrs=await eda.sch_PrimitiveAttribute.getAll();
const names=attrs.filter(a=>a.key==='Name').map(a=>({v:String(a.value||''),x:a.x,y:a.y,pid:a.parentPrimitiveId||''}));
// free-space check: find region in x 650..1250 y 400..760 not within 30 of any comp center, wire point, or name label
const pts=[]; for(const c of comps) pts.push([c.x,c.y]);
for(const w of ws){ const l=w.line||[]; for(let i=0;i<l.length;i+=2) pts.push([l[i],l[i+1]]); }
for(const n of names) pts.push([n.x,n.y]);
const cand=[];
for(let y=760;y>=400;y-=20) for(let x=650;x<=1250;x+=20){
  let d=1e9; for(const p of pts){ const dd=Math.hypot(p[0]-x,p[1]-y); if(dd<d) d=dd; }
  if(d>55) cand.push([x,y,Math.round(d)]);
}
return {comps:comps.sort((a,b)=>a.y-b.y||a.x-b.x), wires, namesNearC4:names.filter(n=>n.x>700&&n.x<1100&&n.y>500&&n.y<760), cand:cand.slice(0,40), counts:{nComp:comps.length,nWire:ws.length,nName:names.length}};
