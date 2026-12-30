const M=39.3700787, log=[], err=[];
// 试验：重建 U3.5 (SPK_L-) 焊盘  1.7mm 圆 / 1.0mm 孔 / 通孔
try{
  const r=await eda.pcb_PrimitivePad.create(
    12, '5', 74.381*M, 25.281*M, 0,
    ['ELLIPSE',66.9,66.9], 'SPK_L-',
    ['ROUND',39.37], 0, 0, 0, true, 1
  );
  log.push('created '+(r?('id='+(r.getState_PrimitiveId?r.getState_PrimitiveId():'obj')):'NULL'));
}catch(e){ err.push('create: '+String(e).slice(0,200)); }

await new Promise(r=>setTimeout(r,500));
const all=await eda.pcb_PrimitivePad.getAll()||[];
const me=all.filter(p=>Math.abs(p.x/M-74.381)<0.02 && Math.abs(p.y/M-25.281)<0.02);
log.push({found:me.map(p=>({n:p.padNumber,net:p.net,L:p.layer,pad:JSON.stringify(p.pad),hole:p.hole?JSON.stringify(p.hole):null,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3)}))});
return {log,err};
