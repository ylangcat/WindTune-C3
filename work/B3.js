const M=39.3700787, X=v=>v*M;
const log=[];
// 1) 删 SPK
let lines=await eda.pcb_PrimitiveLine.getAll();
let d=0;
for(const l of lines){ if(/^SPK_/.test(l.net||'')){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); d++; }catch(e){} } }
for(const v of (await eda.pcb_PrimitiveVia.getAll())){ if(/^SPK_/.test(v.net||'')){ try{ await eda.pcb_PrimitiveVia.delete(v.primitiveId); }catch(e){} } }
log.push({delSPK:d});
await new Promise(r=>setTimeout(r,500));

// 2) 新方案
const T=[
 ['SPK_L-',1,74.38,25.28, 74.38,31.00],['SPK_L-',1,74.38,31.00, 64.79,31.00],['SPK_L-',1,64.79,31.00, 64.79,35.35],
 ['SPK_R-',1,91.38,25.28, 91.38,26.30],['SPK_R-',1,91.38,26.30, 93.00,26.30],['SPK_R-',1,93.00,26.30, 93.00,32.10],
 ['SPK_R-',1,93.00,32.10, 69.79,32.10],['SPK_R-',1,69.79,32.10, 69.79,35.35],
 ['SPK_L+',2,77.38,25.28, 77.38,30.70],['SPK_L+',2,77.38,30.70, 62.29,30.70],['SPK_L+',2,62.29,30.70, 62.29,32.40],
 ['SPK_L+',1,62.29,32.40, 62.29,35.35],
 ['SPK_R+',2,88.38,25.28, 88.38,31.80],['SPK_R+',2,88.38,31.80, 67.29,31.80],['SPK_R+',2,67.29,31.80, 67.29,32.40],
 ['SPK_R+',1,67.29,32.40, 67.29,35.35],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2] of T){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(0.508)); n++; }
  catch(e){ log.push({e:String(e).slice(0,70)}); }
}
for(const [net,x,y] of [['SPK_L+',62.29,32.40],['SPK_R+',67.29,32.40]]){
  try{ await eda.pcb_PrimitiveVia.create(net,X(x),X(y),0.3*M,0.6*M); }catch(e){ log.push({ve:net}); }
}
log.push({created:n});
await new Promise(r=>setTimeout(r,800));

// 3) 全局吸附：线端点/过孔 与 焊盘/过孔 精确共点（<0.08mm 且同网）
const pads=await eda.pcb_PrimitivePad.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const anchors=[];
for(const p of pads) if(p.net) anchors.push({net:p.net,x:p.x,y:p.y});
for(const v of vias) if(v.net) anchors.push({net:v.net,x:v.x,y:v.y});
const NEAR=0.08*M;
let snapped=0;
lines=await eda.pcb_PrimitiveLine.getAll();
for(const l of lines){
  const net=l.net||''; if(!net) continue;
  const upd={};
  for(const [k,px,py] of [['startX',l.startX,l.startY],['endX',l.endX,l.endY]]){
    let best=null,bd=1e9;
    for(const a of anchors){ if(a.net!==net) continue; const dd=Math.hypot(a.x-px,a.y-py); if(dd<bd){bd=dd;best=a;} }
    if(best && bd>0.0001 && bd<NEAR){
      if(k==='startX'){ upd.startX=best.x; upd.startY=best.y; } else { upd.endX=best.x; upd.endY=best.y; }
    }
  }
  if(Object.keys(upd).length){
    try{ await eda.pcb_PrimitiveLine.modify(l.primitiveId,upd); snapped++; }catch(e){}
  }
}
log.push({snapped});
await new Promise(r=>setTimeout(r,600));
try{ await eda.pcb_Document.save(); }catch(e){ log.push('saveErr'); }
return {log};
