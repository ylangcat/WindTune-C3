const M=39.3700787, X=v=>+(v*M).toFixed(4);
const NEW=[[80.861,6.096,80.861,4.85],[80.861,4.85,75.451,4.85],[75.451,4.85,75.451,6.096]];
const DEL=['469d3a3fcea31d7b','6acacf511fe61376','5e42d5b2f3c0974c'];
const log=[],err=[];
for(const s of NEW){
  try{ await eda.pcb_PrimitiveLine.create('+5V',1,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.6)); log.push('new'); }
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
