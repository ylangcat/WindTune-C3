const M=39.3700787, X=v=>v*M;
const log=[];
const lines=await eda.pcb_PrimitiveLine.getAll();
const cur=lines.filter(l=>/^SPK_/.test(l.net||''));
for(const l of cur){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); }catch(e){} }
log.push({deletedNew:cur.length});
for(const id of ['4135fe380a91a2b2','ae60326b49562885']){ try{ await eda.pcb_PrimitiveVia.delete(id); log.push({delVia:id}); }catch(e){} }
await new Promise(r=>setTimeout(r,600));
const seg=[
 ['SPK_R+',1,67.29,35.35,68.22,35.35],['SPK_R+',1,68.22,35.35,68.31,35.26],['SPK_R+',1,68.31,35.26,68.64,35.26],
 ['SPK_R-',1,83.82,24.49,75.37,32.94],['SPK_R-',1,75.37,32.94,73.14,32.94],['SPK_R-',1,73.14,32.94,70.72,35.35],['SPK_R-',1,70.72,35.35,69.79,35.35],
 ['SPK_R+',2,81.28,24.49,70.5,35.26],['SPK_R+',2,70.5,35.26,68.64,35.26],
 ['SPK_L-',1,76.2,24.49,72.87,24.49],['SPK_L-',1,72.87,24.49,64.79,32.57],['SPK_L-',1,64.79,32.57,64.79,35.35],
 ['SPK_L+',1,78.74,24.49,77.46,23.2],['SPK_L+',1,77.46,23.2,71.65,23.2],['SPK_L+',1,71.65,23.2,62.29,32.57],['SPK_L+',1,62.29,32.57,62.29,35.35],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2] of seg){
  try{ await eda.pcb_PrimitiveLine.create(net, lay, X(x1), X(y1), X(x2), X(y2), 0.25*M); n++; }
  catch(e){ log.push({err:String(e).slice(0,100),seg:[net,x1,y1,x2,y2]}); }
}
log.push({restored:n});
await new Promise(r=>setTimeout(r,800));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,4500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
return {log, drc:d.totalCount, v:(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type}))};
