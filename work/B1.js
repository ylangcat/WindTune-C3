const M=39.3700787, X=v=>v*M;
const log=[];
// 清掉 SPK / MONO / U3 的 +5V 支路（保留主轨）
const lines=await eda.pcb_PrimitiveLine.getAll();
const u3nodes=new Set([[89.38,10.28],[89.38,8.6],[89.38,7.6],[75.45,8.6],[75.45,7.6],[75.45,6.1]]);
let d=0;
for(const l of lines){
  const net=l.net||'';
  const x1=l.startX/M,y1=l.startY/M,x2=l.endX/M,y2=l.endY/M;
  const isU3Power = net==='+5V' && ((Math.abs(x1-89.38)<0.1&&Math.abs(y1-10.28)<0.1)||(Math.abs(x2-89.38)<0.1&&Math.abs(y2-10.28)<0.1)
    ||(Math.abs(x1-89.38)<0.1&&Math.abs(x2-89.38)<0.1&&Math.min(y1,y2)>6&&Math.max(y1,y2)<11)
    ||(Math.abs(y1-8.6)<0.1&&Math.abs(y2-8.6)<0.1&&Math.min(x1,x2)>74&&Math.max(x1,x2)<90));
  if(/^SPK_/.test(net) || net==='MONO' || isU3Power){ try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); d++; }catch(e){} }
}
for(const id of ['5f3ca9526529460d','57d2e4682f0f8839']){ try{ await eda.pcb_PrimitiveVia.delete(id); }catch(e){} }
log.push({deleted:d});
await new Promise(r=>setTimeout(r,700));

const T=[
 // 喇叭：L-/L+ 底层走廊 y31/32 + 过孔回顶层；R+/R- 全顶层
 ['SPK_L-',2,74.38,25.28, 74.38,31.00],['SPK_L-',2,74.38,31.00, 64.79,31.00],['SPK_L-',2,64.79,31.00, 64.79,32.40],
 ['SPK_L-',1,64.79,32.40, 64.79,35.35],
 ['SPK_L+',2,77.38,25.28, 77.38,32.00],['SPK_L+',2,77.38,32.00, 62.29,32.00],['SPK_L+',2,62.29,32.00, 62.29,32.40],
 ['SPK_L+',1,62.29,32.40, 62.29,35.35],
 ['SPK_R+',1,88.38,25.28, 88.38,31.50],['SPK_R+',1,88.38,31.50, 67.29,31.50],['SPK_R+',1,67.29,31.50, 67.29,35.35],
 ['SPK_R-',1,91.38,25.28, 91.38,26.30],['SPK_R-',1,91.38,26.30, 93.00,26.30],['SPK_R-',1,93.00,26.30, 93.00,32.60],
 ['SPK_R-',1,93.00,32.60, 69.79,32.60],['SPK_R-',1,69.79,32.60, 69.79,35.35],
 // MONO：从模块上沿绕左侧
 ['MONO',1,77.38,10.28, 77.38,8.60],['MONO',1,79.88,10.28, 79.88,8.60],['MONO',1,79.88,8.60, 72.00,8.60],
 ['MONO',1,72.00,8.60, 72.00,23.40],['MONO',1,72.00,23.40, 67.04,23.40],['MONO',1,67.04,23.40, 67.04,15.75],
 // +5V 走底层，避开焊盘行
 ['+5V',2,89.38,10.28, 89.38,7.60],['+5V',2,89.38,7.60, 75.45,7.60],['+5V',2,75.45,7.60, 75.45,6.10],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2] of T){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(net==='+5V'?0.45:(net==='MONO'?0.25:0.508))); n++; }
  catch(e){ log.push({e:String(e).slice(0,80),seg:[net,x1,y1,x2,y2]}); }
}
log.push({created:n});
for(const [net,x,y] of [['SPK_L-',64.79,32.40],['SPK_L+',62.29,32.40]]){
  try{ const v=await eda.pcb_PrimitiveVia.create(net,X(x),X(y),0.3*M,0.6*M); log.push({via:net,id:v&&v.primitiveId}); }
  catch(e){ log.push({ve:String(e).slice(0,90),net}); }
}
await new Promise(r=>setTimeout(r,1000));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,9000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const dr=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const kinds={}; for(const x of (dr.violations||[])){const k=x.errorType+'|'+x.ruleName;kinds[k]=(kinds[k]||0)+1;}
return {log, drc:dr.totalCount, kinds, items:(dr.violations||[]).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),o1:x.obj1Type,o2:x.obj2Type}))};
