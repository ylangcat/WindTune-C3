const M=39.3700787, X=v=>v*M;
const log=[], err=[];

// 1) 删除原来通向左侧 R9/R10 的三段 MONO 悬空线
for(const id of ['c61caaf418a269d3','a28daa92383a707b','26e1272af7fdb40b']){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('delMONO '+id); }
  catch(e){ err.push('del '+id+': '+e); }
}

// 2) R9 / R10 移到 C1 / C2 输出端右侧（PAM_L / PAM_R 变为焊盘直连）
try{ await eda.pcb_PrimitiveComponent.modify('acdd594c5332cf67',{x:X(91.94),y:X(40.638)}); log.push('R9 -> 91.94,40.64'); }
catch(e){ err.push('R9: '+e); }
try{ await eda.pcb_PrimitiveComponent.modify('65baa3ace5f9d884',{x:X(91.94),y:X(35.558)}); log.push('R10 -> 91.94,35.56'); }
catch(e){ err.push('R10: '+e); }

// 3) MONO：从功放侧旧节点 (79.88,23.40) 沿模块下方 -> 右侧 x=95.40 上行 -> 接混音节点
const L=[
  [79.88,23.40,95.40,23.40],
  [95.40,23.40,95.40,40.64],
  [92.94,40.64,95.40,40.64],
  [92.94,35.56,95.40,35.56],
];
for(const [a,b,c,d] of L){
  try{ await eda.pcb_PrimitiveLine.create('MONO',1,X(a),X(b),X(c),X(d),X(0.25)); log.push('MONO '+a+','+b+'->'+c+','+d); }
  catch(e){ err.push('line '+a+','+b+': '+e); }
}

// 4) 回读焊盘确认
const pads=await eda.pcb_PrimitivePad.getAll();
const mm=v=>+(v/M).toFixed(3);
const chk=(cid)=>pads.filter(p=>(p.primitiveId||'').indexOf(cid)===0).map(p=>({n:p.padNumber,net:p.net,x:mm(p.x),y:mm(p.y)}));
return {log,err,R9:chk('acdd594c5332cf67'),R10:chk('65baa3ace5f9d884'),
  C1_2:pads.filter(p=>(p.primitiveId||'').indexOf('')===0&&p.net==='PAM_L').map(p=>mm(p.x)+','+mm(p.y)),
  PAM_R:pads.filter(p=>p.net==='PAM_R').map(p=>mm(p.x)+','+mm(p.y))};
