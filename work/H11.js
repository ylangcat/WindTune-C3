const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// 1) 删除指向 R9/R10 旧坐标的三条网络多余段
const KILL=[
  // PAM_L 旧路径
  '452185b7abc3b52e','71b64e5613071a31','cf49ab40a3c8a6b7','59300bde97e4194e','61b5adb0ebe62721',
  // PAM_R 旧路径
  '1ac27a89e4f7c561','8ef2febc36397bad','8d43ca2bf1127207','ad98d16097c121b3','a329154954edf657',
  // MONO 旧路径中通向老 R9 位置的部分
  'ac79412433659778','dc76a60839141609','0ee96494f284dd34','0491e77753485512','6a5621a3ecd2d066'
];
for(const id of KILL){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id.slice(0,8)); }
  catch(e){ err.push('del '+id.slice(0,8)+': '+e); }
}

const mk=async(net,lay,a,b,c,d,w,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(a),X(b),X(c),X(d),X(w)); log.push(tag); }
  catch(e){ err.push(tag+': '+e); }
};

// 2) PAM_L : C1.2 -> 右侧 x=98.00 上行 -> R9.1(96,12.5)
await mk('PAM_L',1, 90.591,40.641, 98.000,40.641, 0.25,'PL-1 横');
await mk('PAM_L',1, 98.000,40.641, 98.000,12.500, 0.25,'PL-2 竖');
await mk('PAM_L',1, 98.000,12.500, 96.000,12.500, 0.25,'PL-3 进R9.1');

// 3) PAM_R : C2.2 -> 右侧 x=97.30 上行 -> R10.1(96,16.5)
await mk('PAM_R',1, 90.591,35.561, 97.300,35.561, 0.25,'PR-1 横');
await mk('PAM_R',1, 97.300,35.561, 97.300,16.500, 0.25,'PR-2 竖');
await mk('PAM_R',1, 97.300,16.500, 96.000,16.500, 0.25,'PR-3 进R10.1');

// 4) MONO : U3.4(79.88,8.60) -> 顶部水平通道 -> x=94.00 下行 -> R9.2 / R10.2
await mk('MONO',1, 79.881, 8.601, 94.000, 8.601, 0.25,'MO-1 顶横');
await mk('MONO',1, 94.000, 8.601, 94.000,12.500, 0.25,'MO-2 进R9.2');
await mk('MONO',1, 94.000,12.500, 94.000,16.500, 0.25,'MO-3 接R10.2');

return {log,err};
