const M=39.3700787, X=v=>+(v*M).toFixed(4);
const DEL=['3540087c354e68b4','2228cd88937a8382','c1bcf754a3d204e7','06ad7874bc4bfd0c',
           '5ac510c7e79d48c5','acac6e06af5d5fc2','5a15c2dea492f9a0','795201fe49e90b2b',
           '0590a7c162881fa2','ad797d892d42ae10'];
const NEW=[[41.641,22.352,41.641,25.650],[41.641,25.650,41.641,27.940],[41.641,25.650,39.0895,25.654]];
const log=[],err=[];
for(const s of NEW){
  try{ await eda.pcb_PrimitiveLine.create('GND',1,X(s[0]),X(s[1]),X(s[2]),X(s[3]),X(0.8)); log.push('new '+s.join(',')); }
  catch(e){ err.push('new '+String(e).slice(0,80)); }
  await new Promise(z=>setTimeout(z,180));
}
for(const id of DEL){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id.slice(0,6)); }
  catch(e){ err.push('del '+id.slice(0,6)+' '+String(e).slice(0,60)); }
  await new Promise(z=>setTimeout(z,180));
}
await new Promise(z=>setTimeout(z,400));
return {log,err,n:(await eda.pcb_PrimitiveLine.getAll()).length};
