const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// 1) 删除旧 MONO 绕行段（x=72 竖直 + 悬空尾段）
for(const id of ['321a7601872afa0f','118a7ef379931672']){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('delMONOold '+id); }
  catch(e){ err.push('del '+id+': '+e); }
}

const mk=async(net,lay,a,b,c,d,w,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(a),X(b),X(c),X(d),X(w)); log.push(tag+' ('+a+','+b+')->('+c+','+d+')'); }
  catch(e){ err.push(tag+': '+e); }
};

// 2) MONO：U3 侧 y=8.60 直通左侧混音节点
await mk('MONO',1,72.00,8.60,65.039,8.60,0.25,'MONO-a');
await mk('MONO',1,65.039,8.60,65.039,15.748,0.25,'MONO-b');
await mk('MONO',1,65.039,15.748,65.039,19.812,0.25,'MONO-c');

// 3) PAM_L：C1.2 -> 右侧走廊 -> 模块下方 -> R9.1
await mk('PAM_L',1,90.589,40.64,95.40,40.64,0.25,'PL-1');
await mk('PAM_L',1,95.40,40.64,95.40,23.60,0.25,'PL-2');
await mk('PAM_L',1,95.40,23.60,69.50,23.60,0.25,'PL-3');
await mk('PAM_L',1,69.50,23.60,69.50,15.748,0.25,'PL-4');
await mk('PAM_L',1,69.50,15.748,67.041,15.748,0.25,'PL-5');

// 4) PAM_R：C2.2 -> 外侧走廊 -> R10.1
await mk('PAM_R',1,90.589,35.56,96.20,35.56,0.25,'PR-1');
await mk('PAM_R',1,96.20,35.56,96.20,23.00,0.25,'PR-2');
await mk('PAM_R',1,96.20,23.00,68.00,23.00,0.25,'PR-3');
await mk('PAM_R',1,68.00,23.00,68.00,19.812,0.25,'PR-4');
await mk('PAM_R',1,68.00,19.812,67.041,19.812,0.25,'PR-5');

return {log,err};
