const M=39.3700787, X=v=>v*M;
const log=[];
// 1) 删除旧 SPK 线
const lines=await eda.pcb_PrimitiveLine.getAll();
const old=lines.filter(l=>/^SPK_/.test(l.net||''));
for(const l of old){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); }catch(e){ log.push({delErr:String(e).slice(0,60)}); } }
log.push({deleted:old.length});
await new Promise(r=>setTimeout(r,600));
// 2) 新建
const W=0.508*M;
const seg=[
 ['SPK_L-', 1, 76.07,24.49, 76.07,31.0, W],
 ['SPK_L-', 1, 76.07,31.0,  64.79,31.0, W],
 ['SPK_L-', 1, 64.79,31.0,  64.79,35.35, W],
 ['SPK_L+', 1, 78.61,24.49, 78.61,22.5, W],
 ['SPK_L+', 2, 78.61,22.5,  62.29,22.5, W],
 ['SPK_L+', 1, 62.29,22.5,  62.29,35.35, W],
 ['SPK_R+', 1, 81.15,24.49, 81.15,31.8, W],
 ['SPK_R+', 1, 81.15,31.8,  67.29,31.8, W],
 ['SPK_R+', 1, 67.29,31.8,  67.29,35.35, W],
 ['SPK_R-', 1, 83.69,24.49, 83.69,32.8, W],
 ['SPK_R-', 1, 83.69,32.8,  69.79,32.8, W],
 ['SPK_R-', 1, 69.79,32.8,  69.79,35.35, W],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2,w] of seg){
  try{ await eda.pcb_PrimitiveLine.create(net, lay, X(x1), X(y1), X(x2), X(y2), w); n++; }
  catch(e){ log.push({seg:[net,x1,y1,x2,y2], err:String(e).slice(0,120)}); }
}
log.push({created:n});
// 3) 过孔
for(const [x,y] of [[78.61,22.5],[62.29,22.5]]){
  try{ const v=await eda.pcb_PrimitiveVia.create('SPK_L+', X(x), X(y), 0.3*M, 0.6*M); log.push({via:x+','+y, id:v&&v.primitiveId}); }
  catch(e){ log.push({viaErr:String(e).slice(0,100), at:[x,y]}); }
}
await new Promise(r=>setTimeout(r,900));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
return {log, drc:d.totalCount, v:(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type}))};
