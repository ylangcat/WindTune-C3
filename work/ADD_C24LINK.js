const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[],err=[];
try{
  const r=await eda.pcb_PrimitiveLine.create('+5V',1,X(97.9297),X(56.769),X(97.0),X(56.769),X(0.5),false);
  log.push('line +5V C24->D2 id='+(r&&r.primitiveId));
}catch(e){ err.push(String(e).slice(0,150)); }
await new Promise(z=>setTimeout(z,300));
return {log,err};
