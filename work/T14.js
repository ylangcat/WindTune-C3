const M=39.3700787, X=v=>+(v*M).toFixed(4);
const NEW=[[76.949,6.096,76.949,7.45],[76.949,7.45,63.36,7.45]];
const DEL=['361ca94d4a43ca93','ec5bd5f9921bf63c'];
const log=[],err=[];
for(const s of NEW){
  try{ await eda.pcb_PrimitiveLine.create('GND',1,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.6)); log.push('new'); }
  catch(e){ err.push('new '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,180));
}
for(const id of DEL){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id.slice(0,6)); }
  catch(e){ err.push('del '+String(e).slice(0,60)); }
  await new Promise(z=>setTimeout(z,180));
}
await new Promise(z=>setTimeout(z,400));
return {log,err,n:(await eda.pcb_PrimitiveLine.getAll()).length};
