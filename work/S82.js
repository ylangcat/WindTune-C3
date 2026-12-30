const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[],err=[];
const YV=36.8;
const SPK=[['SPK_L+',62.291],['SPK_L-',64.790],['SPK_R+',67.290],['SPK_R-',69.789]];
for(const [net,x] of SPK){
  try{ const l=await eda.pcb_PrimitiveLine.create(net,1,X(x),X(34.0004),X(x),X(YV),X(0.5),false);
       log.push('line '+net+' '+((l&&l.getState_PrimitiveId)?l.getState_PrimitiveId().slice(0,8):'ok')); }
  catch(e){ err.push('line '+net+' '+String(e&&e.message||e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,130));
  try{ const v=await eda.pcb_PrimitiveVia.create(net,X(x),X(YV),X(0.4),X(0.8));
       log.push('via '+net+' '+((v&&v.getState_PrimitiveId)?v.getState_PrimitiveId().slice(0,8):'ok')); }
  catch(e){ err.push('via '+net+' '+String(e&&e.message||e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,130));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {log,err};
