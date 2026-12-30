const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// 1) 清除 EDA 自动补线（C1/C2 被推挤时自动生成的）以及需要重排的 MONO 段
const DEL=[
  ['f1b9272a5d8a6bcd','PAM_L auto'],
  ['d2004fead8fad1aa','PAM_L auto'],
  ['0ba8d71f11e4a1f8','PAM_R auto'],
  ['d6fea671e86907ed','PAM_R auto'],
  ['76246ab35aa67425','PAM_R auto'],
  ['c4bbfd7826a94924','MONO auto'],
  ['7ff3bdb64789a9de','MONO-a'],
  ['02bd4e45fba2f6e3','MONO-b'],
];
for(const [id,t] of DEL){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+t); }
  catch(e){ err.push('del '+t+': '+e); }
}

// 2) MONO 改走 x=64.77 走廊（R6.1 +3V3 与 R6.2 ENC_SW 之间的 0.87mm 缝隙正中）
const mk=async(net,a,b,c,d,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,1,X(a),X(b),X(c),X(d),X(0.25)); log.push(tag+' ('+a+','+b+')->('+c+','+d+')'); }
  catch(e){ err.push(tag+': '+e); }
};
await mk('MONO',72.00,8.60,64.77,8.60,'MONO-a2');
await mk('MONO',64.77,8.60,64.77,15.748,'MONO-b2');
await mk('MONO',64.77,15.748,65.039,15.748,'MONO-d2');

return {log,err};
