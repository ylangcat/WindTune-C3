const M=39.3700787, X=v=>v*M;
const log=[];
// 1) 删掉刚做的 4 条喇叭线
const lines=await eda.pcb_PrimitiveLine.getAll();
let d=0;
for(const l of lines){ if(/^SPK_/.test(l.net||'')){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); d++; }catch(e){} } }
log.push({delSPK:d});
await new Promise(r=>setTimeout(r,600));
// 2) 重建：L2 长走 + 过孔回 L1 进 J2 贴片焊盘
const T=[
 ['SPK_L-',2,74.38,25.28, 74.38,26.90],['SPK_L-',2,74.38,26.90, 64.79,26.90],['SPK_L-',2,64.79,26.90, 64.79,33.20],
 ['SPK_L-',1,64.79,33.20, 64.79,35.35],
 ['SPK_L+',1,77.38,25.28, 77.38,31.00],['SPK_L+',1,77.38,31.00, 62.29,31.00],['SPK_L+',1,62.29,31.00, 62.29,35.35],
 ['SPK_R+',1,88.38,25.28, 88.38,32.10],['SPK_R+',1,88.38,32.10, 67.29,32.10],['SPK_R+',1,67.29,32.10, 67.29,35.35],
 ['SPK_R-',2,91.38,25.28, 91.38,28.00],['SPK_R-',2,91.38,28.00, 69.79,28.00],['SPK_R-',2,69.79,28.00, 69.79,33.60],
 ['SPK_R-',1,69.79,33.60, 69.79,35.35],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2] of T){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(0.508)); n++; }
  catch(e){ log.push({e:String(e).slice(0,80),net}); }
}
log.push({created:n});
// 3) 两个换层过孔
for(const [x,y] of [[64.79,33.20],[69.79,33.60]]){
  try{ const v=await eda.pcb_PrimitiveVia.create('SPK_'+'(x)',0,0,0,0); }catch(e){}
}
await new Promise(r=>setTimeout(r,300));
// 上面占位失败，正式创建
const netA=[['SPK_L-',64.79,33.20],['SPK_R-',69.79,33.60]];
for(const [net,x,y] of netA){
  try{ const v=await eda.pcb_PrimitiveVia.create(net, X(x), X(y), 0.3*M, 0.6*M); log.push({via:net,id:v&&v.primitiveId}); }
  catch(e){ log.push({ve:String(e).slice(0,100),net}); }
}
await new Promise(r=>setTimeout(r,900));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,7000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.closeDocument(PCB); }catch(e){}
await new Promise(r=>setTimeout(r,2000));
try{ await eda.dmt_EditorControl.openDocument(PCB); }catch(e){}
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); }catch(e){}
await new Promise(r=>setTimeout(r,7000));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,7000));
try{ await eda.pcb_Document.save(); }catch(e){}
const dr=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const kinds={}; for(const x of (dr.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type; kinds[k]=(kinds[k]||0)+1;}
return {log, drc:dr.totalCount, kinds, items:(dr.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type,x:mm(x.position.x),y:mm(x.position.y),md:x.minDistance,c:x.clearance}))};
