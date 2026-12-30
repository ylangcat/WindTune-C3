const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
// 并查集：节点 = 线段/过孔/焊盘
const nodes=[]; const idx={};
function add(id,o){ idx[id]=nodes.length; nodes.push(o); }
for(const l of lines) add('L'+l.primitiveId,{t:'L',net:l.net||'',layer:l.layer,pts:[[l.startX/U,l.startY/U],[l.endX/U,l.endY/U]]});
for(const v of vias) add('V'+v.primitiveId,{t:'V',net:v.net||'',layer:12,pts:[[v.x/U,v.y/U],[v.x/U,v.y/U]]});
for(const p of pads) add('P'+p.primitiveId,{t:'P',net:p.net||'',layer:p.layer,pts:[[p.x/U,p.y/U]],num:String(p.padNumber),id:p.primitiveId});
const par=nodes.map((_,i)=>i);
const find=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;};
const uni=(a,b)=>{a=find(a);b=find(b);if(a!==b)par[b]=a;};
const EPS=0.02;
function layers(n){ return n.layer===12 ? [1,2] : [n.layer]; }
for(let i=0;i<nodes.length;i++){
  for(let j=i+1;j<nodes.length;j++){
    const A=nodes[i],B=nodes[j];
    if(A.net!==B.net) continue;
    const la=layers(A), lb=layers(B);
    if(!la.some(x=>lb.includes(x))) continue;
    let hit=false;
    for(const p of A.pts) for(const q of B.pts){ if(Math.abs(p[0]-q[0])<EPS&&Math.abs(p[1]-q[1])<EPS){hit=true;} }
    if(!hit) continue;
    uni(i,j);
  }
}
const byNet={};
nodes.forEach((n,i)=>{ if(!n.net) return; (byNet[n.net]=byNet[n.net]||[]).push(i); });
const res={};
for(const k of Object.keys(byNet)){
  const roots=new Set(byNet[k].map(i=>find(i)));
  res[k]={islands:roots.size, count:byNet[k].length};
}
const watch=['SPK_L-','SPK_L+','SPK_R+','SPK_R-','+5V','MONO','PAM_L','PAM_R','GND'];
const out={}; for(const w of watch) out[w]=res[w];
return out;
