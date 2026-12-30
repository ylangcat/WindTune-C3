const U = 39.3700787, mm = v => +(v/U).toFixed(2);
const lines = await eda.pcb_PrimitiveLine.getAll();
const comps = await eda.pcb_PrimitiveComponent.getAll();
const vias  = await eda.pcb_PrimitiveVia.getAll();
const nodes = [];
for (const c of comps) {
  let pads=[]; try { pads = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId); } catch(e){ continue; }
  for (const p of pads) if (p.net) nodes.push({x:p.x,y:p.y,net:p.net,tag:c.designator+'.'+p.padNumber,th:true});
}
const segStart = [];
for (const l of lines) {
  if (!l.net) continue;
  const i0 = nodes.length; nodes.push({x:l.startX,y:l.startY,net:l.net,tag:'e'});
  nodes.push({x:l.endX,y:l.endY,net:l.net,tag:'e'});
  segStart.push({ i0, net:l.net, x1:l.startX, y1:l.startY, x2:l.endX, y2:l.endY });
}
for (const v of vias) if (v.net) nodes.push({x:v.x,y:v.y,net:v.net,tag:'via',th:true});

const par = nodes.map((_,i)=>i);
function find(i){ while (par[i]!==i){ par[i]=par[par[i]]; i=par[i]; } return i; }
function uni(a,b){ a=find(a); b=find(b); if(a!==b) par[b]=a; }
const TOL = 0.2*U;
for (let i=0;i<nodes.length;i++) for (let j=i+1;j<nodes.length;j++) {
  if (nodes[i].net!==nodes[j].net) continue;
  if (Math.hypot(nodes[i].x-nodes[j].x, nodes[i].y-nodes[j].y) <= TOL) uni(i,j);
}
for (let i=0;i<nodes.length;i++) for (const s of segStart) {
  if (s.net!==nodes[i].net) continue;
  const dx=s.x2-s.x1, dy=s.y2-s.y1, L2=dx*dx+dy*dy; if(!L2) continue;
  let t=((nodes[i].x-s.x1)*dx+(nodes[i].y-s.y1)*dy)/L2; t=Math.max(0,Math.min(1,t));
  if (Math.hypot(nodes[i].x-(s.x1+t*dx), nodes[i].y-(s.y1+t*dy)) <= TOL) uni(i, s.i0);
}
const groups = {};
nodes.forEach((n,i)=>{ const r=find(i); (groups[n.net]=groups[n.net]||{})[r]=1; });
const split = [];
const detail = [];
for (const net of Object.keys(groups)) {
  const roots = Object.keys(groups[net]);
  if (roots.length>1) {
    split.push({ net, blocks: roots.length });
    const blocks = {};
    nodes.forEach((n,i)=>{ if(n.net!==net) return; const r=find(i); (blocks[r]=blocks[r]||[]).push(n); });
    for (const r of Object.keys(blocks)) {
      const bs=blocks[r];
      const xs=bs.map(n=>n.x), ys=bs.map(n=>n.y);
      const thV=bs.filter(n=>n.th).length;
      const labels=bs.filter(n=>n.tag!=='e'&&n.tag!=='via').map(n=>n.tag).slice(0,6);
      detail.push({ net, n:bs.length, th:thV, labels,
        bbox:[mm(Math.min(...xs)),mm(Math.min(...ys)),mm(Math.max(...xs)),mm(Math.max(...ys))] });
    }
  }
}
return { pads: nodes.filter(n=>n.tag!=='e'&&n.tag!=='via').length, nets: Object.keys(groups).length, split, detail };
