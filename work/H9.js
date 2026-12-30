const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// A) 删除错位残留的 AUDIO 段 + 全部 MONO 段（后面统一重建）
const killLine=(pred,tag)=>{
  return (async()=>{
    for(const l of await eda.pcb_PrimitiveLine.getAll()){
      if(pred(l)) { try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del '+tag); }catch(e){ err.push(tag+': '+e); } }
    }
  })();
};
await killLine(l=>l.net==='MONO','MONO');
await killLine(l=>l.net==='AUDIO_L'&&l.startX>X(90.5),'AUDIO_L');
await killLine(l=>l.net==='AUDIO_R'&&l.startX>X(90.5)&&l.startY<X(37),'AUDIO_R');

const mk=async(net,lay,a,b,c,d,w,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(a),X(b),X(c),X(d),X(w)); log.push(tag); }
  catch(e){ err.push(tag+': '+e); }
};

// B) AUDIO_L：C1.1 -> U2.7 方向
await mk('AUDIO_L',1,89.751,40.64,89.751,39.05,0.25,'AL-1');
await mk('AUDIO_L',1,89.751,39.05,87.69,39.05,0.25,'AL-2');
// C) AUDIO_R：C2.1 -> U2.8 方向
await mk('AUDIO_R',1,89.751,35.56,86.79,38.10,0.25,'AR-1');

// D) MONO：U3.3 / U3.4 -> 上方 -> 绕开 ENC_SW -> 从下方进入混音节点
await mk('MONO',1,77.381,10.279,77.381,8.60,0.25,'M1');
await mk('MONO',1,79.881,10.279,79.881,8.60,0.25,'M2');
await mk('MONO',1,79.881,8.60,77.381,8.60,0.25,'M3');
await mk('MONO',1,77.381,8.60,72.00,8.60,0.25,'M4');
await mk('MONO',1,72.00,8.60,70.00,8.60,0.25,'M5');
await mk('MONO',1,70.00,8.60,70.00,21.00,0.25,'M6');
await mk('MONO',1,70.00,21.00,65.039,21.00,0.25,'M7');
await mk('MONO',1,65.039,21.00,65.039,19.812,0.25,'M8');
await mk('MONO',1,65.039,19.812,65.039,15.748,0.25,'M9');

// E) +5V：打通 U3.1 侧与 C5 侧的断岛
await mk('+5V',2,89.38,10.28,89.38,29.03,0.45,'V5-1');
await mk('+5V',2,89.38,29.03,90.40,29.03,0.45,'V5-2');

return {log,err};
