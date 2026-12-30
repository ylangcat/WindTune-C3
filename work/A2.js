const M=39.3700787, X=v=>v*M;
const log=[];
const T=[
 // 喇叭四路（L1/L2 交错，避开 J2 的贴片卡扣焊盘）
 ['SPK_L-',2,74.38,25.28, 74.38,27.20, 0.508],
 ['SPK_L-',2,74.38,27.20, 64.79,27.20, 0.508],
 ['SPK_L-',2,64.79,27.20, 64.79,35.35, 0.508],
 ['SPK_L+',1,77.38,25.28, 77.38,31.00, 0.508],
 ['SPK_L+',1,77.38,31.00, 62.29,31.00, 0.508],
 ['SPK_L+',1,62.29,31.00, 62.29,35.35, 0.508],
 ['SPK_R+',1,88.38,25.28, 88.38,32.10, 0.508],
 ['SPK_R+',1,88.38,32.10, 67.29,32.10, 0.508],
 ['SPK_R+',1,67.29,32.10, 67.29,35.35, 0.508],
 ['SPK_R-',2,91.38,25.28, 91.38,28.60, 0.508],
 ['SPK_R-',2,91.38,28.60, 69.79,28.60, 0.508],
 ['SPK_R-',2,69.79,28.60, 69.79,35.35, 0.508],
 // MONO 音频入
 ['MONO',1,77.38,10.28, 77.38,23.40, 0.25],
 ['MONO',1,79.88,10.28, 79.88,23.40, 0.25],
 ['MONO',1,79.88,23.40, 67.04,23.40, 0.25],
 ['MONO',1,67.04,23.40, 67.04,19.81, 0.25],
 ['MONO',1,67.04,19.81, 67.04,15.75, 0.25],
 // +5V 走底层到 C22
 ['+5V',2,89.38,10.28, 89.38,8.60, 0.45],
 ['+5V',2,89.38,8.60, 75.45,8.60, 0.45],
 ['+5V',2,75.45,8.60, 75.45,6.10, 0.45],
];
let n=0;
for(const [net,lay,x1,y1,x2,y2,w] of T){
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w)); n++; }
  catch(e){ log.push({e:String(e).slice(0,90),seg:[net,x1,y1,x2,y2]}); }
}
log.push({created:n});
await new Promise(r=>setTimeout(r,900));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){}
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.closeDocument(PCB); }catch(e){}
await new Promise(r=>setTimeout(r,1800));
try{ await eda.dmt_EditorControl.openDocument(PCB); }catch(e){}
try{ await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
const d=await eda.pcb_Drc.checkDetailed({});
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const kinds={}; for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type; kinds[k]=(kinds[k]||0)+1;}
return {log, drc:d.totalCount, kinds, items:(d.violations||[]).map(x=>({e:x.errorType,o1:x.obj1Type,o2:x.obj2Type,x:mm(x.position.x),y:mm(x.position.y),md:x.minDistance,c:x.clearance}))};
