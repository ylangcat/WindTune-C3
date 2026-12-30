const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,900));
const M = 39.3700787, TOL = 0.2;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const lines = await eda.pcb_PrimitiveLine.getAll();
const pads = [];
for (const c of comps) {
  const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
  for (const p of ps) if (p.net) pads.push({d:c.designator, n:String(p.padNumber), net:p.net, x:p.x/M, y:p.y/M});
}
const segs = lines.filter(l=>l.net).map(l=>({net:l.net, s:[l.startX/M,l.startY/M], e:[l.endX/M,l.endY/M], layer:l.layer}));
// 并查集
const key = (p)=>p[0].toFixed(2)+'_'+p[1].toFixed(2);
const par = {};
const find = (a)=>{ while(par[a]!==a){ par[a]=par[par[a]]; a=par[a]; } return a; };
const uni = (a,b)=>{ a=find(a); b=find(b); if(a!==b) par[a]=b; };
const nodes = [];
const add = (p)=>{ const k=key(p); if(!(k in par)){ par[k]=k; nodes.push(p); } return k; };
for (const p of pads) add([p.x,p.y]);
for (const s of segs) { add(s.s); add(s.e); }
// 端点合并（容差）
const ks = Object.keys(par);
for (let i=0;i<ks.length;i++) for (let j=i+1;j<ks.length;j++){
  const [x1,y1]=ks[i].split('_').map(Number), [x2,y2]=ks[j].split('_').map(Number);
  if (Math.abs(x1-x2)<TOL && Math.abs(y1-y2)<TOL) uni(ks[i],ks[j]);
}
for (const s of segs) uni(key(s.s), key(s.e));
// T 型：点落在线段上
const onSeg = (p, s) => {
  const [x,y]=p, [x1,y1]=s.s, [x2,y2]=s.e;
  const dx=x2-x1, dy=y2-y1, L2=dx*dx+dy*dy;
  if (L2 < 1e-9) return false;
  let t=((x-x1)*dx+(y-y1)*dy)/L2; if(t<0||t>1) return false;
  const px=x1+t*dx, py=y1+t*dy;
  return Math.hypot(x-px,y-py) < 0.15;
};
for (const s of segs) for (const p of nodes) if (onSeg(p,s)) uni(key(p), key(s.s));
// 每网络统计
const byNet = {};
for (const p of pads) (byNet[p.net]=byNet[p.net]||{pads:[],roots:new Set()}).pads.push(p);
for (const p of pads) byNet[p.net].roots.add(find(key([p.x,p.y])));
const segRoots = {};
for (const s of segs) { const n=s.net; (segRoots[n]=segRoots[n]||new Set()).add(find(key(s.s))); }
const problems = [];
for (const [net, info] of Object.entries(byNet)) {
  if (info.pads.length < 2) { problems.push({net, issue:'单焊盘网络', pads:info.pads.map(p=>p.d+'.'+p.n)}); continue; }
  if (info.roots.size > 1) {
    const groups = {};
    for (const p of info.pads) { const r=find(key([p.x,p.y])); (groups[r]=groups[r]||[]).push(p.d+'.'+p.n); }
    problems.push({ net, issue:'网络被分成 '+info.roots.size+' 块', groups:Object.values(groups) });
  }
}
// 浮空铜（有 net 但没连到该网络的任何焊盘）
const orphan = [];
for (const [net, roots] of Object.entries(segRoots)) {
  const padRoots = byNet[net] ? byNet[net].roots : new Set();
  for (const r of roots) if (!padRoots.has(r)) orphan.push(net);
}
let drc=null, drcErr=null;
try { drc = await eda.pcb_Drc.check(false,false,false); } catch(e){ drcErr=String(e).slice(0,150); }
return { padCount: pads.length, netCount: Object.keys(byNet).length, problems, orphanNets:[...new Set(orphan)], drc, drcErr };
