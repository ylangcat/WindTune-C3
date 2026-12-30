const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// 清空 PAM_L / PAM_R 全部走线，按通道互换方案重建
for(const l of await eda.pcb_PrimitiveLine.getAll()){
  if(l.net==='PAM_L'||l.net==='PAM_R'){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del '+l.net); }
    catch(e){ err.push('del: '+e); }
  }
}
const mk=async(net,a,b,c,d,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,1,X(a),X(b),X(c),X(d),X(0.25)); log.push(tag); }
  catch(e){ err.push(tag+': '+e); }
};
// PAM_L 走外侧 x=96.20，回程走下方 y=23.00
await mk('PAM_L',90.589,40.64,96.20,40.64,'PL1');
await mk('PAM_L',96.20,40.64,96.20,23.00,'PL2');
await mk('PAM_L',96.20,23.00,69.50,23.00,'PL3');
await mk('PAM_L',69.50,23.00,69.50,15.748,'PL4');
await mk('PAM_L',69.50,15.748,67.041,15.748,'PL5');
// PAM_R 走内侧 x=95.40，回程走上方 y=23.60
await mk('PAM_R',90.589,35.56,95.40,35.56,'PR1');
await mk('PAM_R',95.40,35.56,95.40,23.60,'PR2');
await mk('PAM_R',95.40,23.60,68.00,23.60,'PR3');
await mk('PAM_R',68.00,23.60,68.00,19.812,'PR4');
await mk('PAM_R',68.00,19.812,67.041,19.812,'PR5');

return {log,err};
