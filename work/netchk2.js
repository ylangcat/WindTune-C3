// 自写并查集：焊盘/线段端点按 0.2mm 容差合并，再统计每网连通块数
const lines = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const vias  = await eda.pcb_PrimitiveVia.getAll();
const nodes = [];  // {x,y,net}
for (const c of comps) {
  let pads=[]; try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){ continue; }
  for (const p of pads) if (p.net) nodes.push({x:p.x, y:p.y, net:p.net, tag:'PAD:'+c.designator+'.'+p.padNumber});
}
const segs = [];
for (const l of lines) {
  if (!l.net) continue;
  nodes.push({x:l.startX, y:l.startY, net:l.net, tag:'end'});
  nodes.push({x:l.endX,   y:l.endY,   net:l.net, tag:'end'});
  segs.push(l);
}
for (const v of vias) if (v.net) nodes.push({x:v.x, y:v.y, net:v.net, tag:'via'});

const par = nodes.map((_,i)=>i);
const find = i => { while (par[i]!==i) { par[i]=par[par[i]]; i=par[i]; } return i; };
const uni = (a,b) => { a=find(a); b=find(b); if(a!==b) par[b]=a; };
const TOL = 0.2*39.3700787; // 0.2mm 容差（mil）
for (let i=0;i<nodes.length;i++)
  for (let j=i+1;j<nodes.length;j++) {
    if (nodes[i].net!==nodes[j].net) continue;
    if (Math.hypot(nodes[i].x-nodes[j].x, nodes[i].y-nodes[j].y) <= TOL) uni(i,j);
  }
// 点落在另一段线上（T 型接点）
for (let i=0;i<nodes.length;i++)
  for (const s of segs) {
    if (s.net!==nodes[i].net) continue;
    const dx=s.endX-s.startX, dy=s.endY-s.startY;
    const L2=dx*dx+dy*dy; if(!L2) continue;
    let t=((nodes[i].x-s.startX)*dx+(nodes[i].y-s.startY)*dy)/L2;
    t=Math.max(0,Math.min(1,t));
    const px=s.startX+t*dx, py=s.startY+t*dy;
    if (Math.hypot(nodes[i].x-px, nodes[i].y-py) <= TOL) uni(i, -1);
  }
// 用线段两两共享端点以外，再按线段本身 merge（同网段共端点已在 nodes 里体现）
const byNet = {};
nodes.forEach((n,i)=>{ (byNet[n.net]=byNet[n.net]||[]).push(i); });
const report = [];
for (const net of Object.keys(byNet)) {
  const ids = byNet[net].map(i=>find(i));
  const roots = new Set(ids);
  const unpinned = nodes.filter(n=>n.net===net && n.tag==='PAD').length;
  if (roots.size>1) report.push({ net, blocks: roots.size, nodes: byNet[net].length, pads: unpinned });
}
const allNets = Object.keys(byNet).length;
const padCount = nodes.filter(n=>n.tag.startsWith('PAD')).length;
return { nets: allNets, pads: padCount, split: report };
