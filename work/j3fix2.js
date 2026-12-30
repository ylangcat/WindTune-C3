const U = 39.3700787, M = v => v*U;
const log = [];
// 1) 删除旧 ANT 斜线
try { await eda.pcb_PrimitiveLine.delete('ebf263094522e9d6'); log.push('delANT ok'); }
catch(e){ log.push('delANT '+e.message); }
// 2) 删除挡路的 GND 竖线 + 斜线（斜线删后其端点悬在 ANT 旁侧会超距）
for (const id of ['518b19861ba1b7de','b79684a958714868']) {
  try { await eda.pcb_PrimitiveLine.delete(id); log.push('delGND '+id+' ok'); }
  catch(e){ log.push('delGND '+id+' '+e.message); }
}
await new Promise(r=>setTimeout(r,500));
// 3) J3 上移到 (94,45)，让 3 号脚离开安装孔
const comps = await eda.pcb_PrimitiveComponent.getAll();
const j3 = comps.find(c=>c.designator==='J3');
try { await eda.pcb_PrimitiveComponent.modify(j3.primitiveId, { x: M(94), y: M(45), rotation: 0 }); log.push('moveJ3 ok'); }
catch(e){ log.push('moveJ3 '+e.message); }
await new Promise(r=>setTimeout(r,700));
// 4) 重走 ANT：东 → 北 → 从 1/2 号焊盘中间的缺口平推进芯
const pts = [[85.51,42.1],[88.5,42.1],[88.5,45],[94,45]];
for (let i=0;i<pts.length-1;i++){
  try {
    await eda.pcb_PrimitiveLine.create('ANT',1, M(pts[i][0]),M(pts[i][1]), M(pts[i+1][0]),M(pts[i+1][1]), 20);
    log.push('ant '+pts[i]+'->'+pts[i+1]+' ok');
  } catch(e){ log.push('ant '+i+' '+e.message); }
}
return { log };
