const M=39.3700787, X=v=>v*M;
const log=[], err=[];
const mk=async(net,lay,a,b,c,d,w,tag)=>{
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(a),X(b),X(c),X(d),X(w)); log.push(tag+(r?' ok':' NULL')); }
  catch(e){ err.push(tag+': '+String(e).slice(0,80)); }
};
// PAM_L : C1.2 -> 右侧 x=98.00 上行 -> R9.1(96,12.5)
await mk('PAM_L',1, 90.591,40.641, 98.000,40.641, 0.25,'PL-1');
await mk('PAM_L',1, 98.000,40.641, 98.000,12.500, 0.25,'PL-2');
await mk('PAM_L',1, 98.000,12.500, 96.000,12.500, 0.25,'PL-3');
// PAM_R : C2.2 -> 右侧 x=97.30 上行 -> R10.1(96,16.5)
await mk('PAM_R',1, 90.591,35.561, 97.300,35.561, 0.25,'PR-1');
await mk('PAM_R',1, 97.300,35.561, 97.300,16.500, 0.25,'PR-2');
await mk('PAM_R',1, 97.300,16.500, 96.000,16.500, 0.25,'PR-3');
// MONO : U3.4(79.88,8.60) -> 顶部通道 -> x=94.00 下行 -> R9.2 / R10.2
await mk('MONO',1, 79.881, 8.601, 94.000, 8.601, 0.25,'MO-1');
await mk('MONO',1, 94.000, 8.601, 94.000,12.500, 0.25,'MO-2');
await mk('MONO',1, 94.000,12.500, 94.000,16.500, 0.25,'MO-3');
return {log,err};
