const M=39.3700787, X=v=>+(v*M).toFixed(4);
const NEW=[[76.949,6.096,76.949,7.45],[76.949,7.45,63.36,7.45],[63.36,7.45,63.36,7.06]];
const log=[],err=[];
for(const s of NEW){
  try{ await eda.pcb_PrimitiveLine.create('GND',1,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.6)); log.push('new '+s.join(',')); }
  catch(e){ err.push('new '+String(e).slice(0,70)); }
  await new Promise(z=>setTimeout(z,250));
}
await new Promise(z=>setTimeout(z,500));
const L=(await eda.pcb_PrimitiveLine.getAll())||[];
return {log,err,n:L.length};
