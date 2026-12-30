const M=39.3700787, X=v=>v*M;
const log=[];
// C5 地线的竖直长走线改用铺铜+短过孔，给 SPK_R- 让路
const lines=await eda.pcb_PrimitiveLine.getAll();
const stitch=lines.find(l=>{const x1=l.startX/M,y1=l.startY/M,x2=l.endX/M,y2=l.endY/M;
  return Math.abs(x1-91.86)<0.1&&Math.abs(x2-91.86)<0.1&&Math.min(y1,y2)>29&&Math.max(y1,y2)>40;});
if(stitch){ try{ await eda.pcb_PrimitiveLine.delete(stitch.primitiveId); log.push({delStitch:stitch.primitiveId}); }catch(e){} }
await new Promise(r=>setTimeout(r,400));

const T=[
 ['SPK_L-',1,74.38,25.28, 74.38,28.10],['SPK_L-',1,74.38,28.10, 64.79,28.10],['SPK_L-',1,64.79,28.10, 64.79,41.60],
 ['SPK_L+',2,77.38,25.28, 77.38,29.00],['SPK_L+',2,77.38,29.00, 62.29,29.00],['SPK_L+',2,62.29,29.00, 62.29,33.50],
 ['SPK_L+',1,62.29,33.50, 62.29,41.60],
 ['SPK_R+',1,88.88,25.28, 88.88,30.00],['SPK_R+',1,88.88,30.00, 67.29,30.00],['SPK_R+',1,67.29,30.00, 67.29,41.60],
 ['SPK_R-',1,91.88,25.28, 91.88,26.30],['SPK_R-',1,91.88,26.30, 93.60,26.30],['SPK_R-',1,93.60,26.30, 93.60,31.10],
 ['SPK_R-',1,93.60,31.10, 69.79,31.10],['SPK_R-',1,69.79,31.10, 69.79,41.60],
 // C5.2 地：短接到过孔
 ['GND',1,91.86,29.21, 92.70,29.21],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2] of T){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(net==='GND'?0.25:0.508)); n++; }
  catch(e){ log.push({e:String(e).slice(0,70),net}); }
}
try{ await eda.pcb_PrimitiveVia.create('GND',X(92.70),X(29.21),0.3*M,0.6*M); log.push('viaGND'); }catch(e){ log.push({ve:1}); }
try{ await eda.pcb_PrimitiveVia.create('SPK_L+',X(62.29),X(33.50),0.3*M,0.6*M); log.push('viaL+'); }catch(e){ log.push({ve:2}); }
log.push({created:n});
await new Promise(r=>setTimeout(r,1200));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,9000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const idx={};
for(const p of await eda.pcb_PrimitivePad.getAll()) idx[p.primitiveId]='焊盘'+p.padNumber+' '+p.net;
for(const l of await eda.pcb_PrimitiveLine.getAll()) idx[l.primitiveId]='线 '+l.net+' L'+l.layer+' ('+mm(l.startX)+','+mm(l.startY)+')->('+mm(l.endX)+','+mm(l.endY)+')';
for(const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId]='孔 '+v.net+' ('+mm(v.x)+','+mm(v.y)+')';
return {log, drc:d.totalCount, list:(d.violations||[]).map(x=>({e:x.errorType,x:mm(x.position.x),y:mm(x.position.y),d1:idx[x.obj1]||x.obj1Type,d2:idx[x.obj2]||x.obj2Type}))};
