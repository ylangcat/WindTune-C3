const M=39.3700787, X=v=>v*M;
const log=[];
for(const id of ['ad172f348e9a700c','abc336d88354ceb8']){ try{ await eda.pcb_PrimitiveVia.delete(id); log.push({via:id}); }catch(e){} }
for(const id of ['9ecf8b5811126e5f','1b6e8c19bcc51a69','3c6518a95bb2c4f4','bb1ef2566f871100']){ try{ await eda.pcb_PrimitiveLine.delete(id); log.push({line:id}); }catch(e){} }
await new Promise(r=>setTimeout(r,600));
// 精确坐标修正 SPK / MONO / +5V 端点
const fix=[
 ['SPK_L-',76.073,24.486,72.87,24.49],['SPK_L-',78.613,24.486,null,null],
 ['SPK_L+',78.613,24.486,77.46,23.2],
 ['SPK_R+',81.153,24.486,70.5,35.26],
 ['SPK_R-',83.693,24.486,75.37,32.94],
 ['MONO',81.153,11.074,83.69,11.07],
 ['MONO',83.693,11.074,83.21,15.75],
 ['+5V',76.073,11.074,75.45,10.32],
 ['+5V',76.073,11.074,73.36,13.91],
];
const lines=await eda.pcb_PrimitiveLine.getAll();
for(const [net,sx,sy,ex,ey] of fix){
  if(ex===null) continue;
  const cand=lines.find(l=>l.net===net && Math.abs(l.startX/M-sx)<0.02 && Math.abs(l.startY/M-sy)<0.02);
  if(cand){ try{ await eda.pcb_PrimitiveLine.modify(cand.primitiveId,{startX:X(sx),startY:X(sy)}); log.push({snap:net}); }catch(e){ log.push({e:String(e).slice(0,70)}); } }
  else log.push({miss:net,sx,sy});
}
await new Promise(r=>setTimeout(r,900));
try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
await new Promise(r=>setTimeout(r,5000));
try{ await eda.pcb_Document.save(); }catch(e){}
const d=await eda.pcb_Drc.checkDetailed({});
const t={};for(const x of (d.violations||[])){const k=x.errorType+'|'+x.obj1Type+'/'+x.obj2Type;t[k]=(t[k]||0)+1;}
return {log, drc:d.totalCount, kinds:t};
