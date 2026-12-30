const U=39.3700787, mil=mm=>+(mm*U).toFixed(3), log=[], err=[];
const L=(x1,y1,x2,y2,w,net,layer)=>[x1,y1,x2,y2,w,net,layer];

// 1) 删旧 +5V 绕行段（pad1->C5->via）
for(const id of ['050f359dadee09d1','20214391f4fac858']){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del line '+id); }
  catch(e){ err.push('delLine '+id+' '+String(e&&e.message||e).slice(0,60)); }
}
// 2) 删 L2 跳线
try{ await eda.pcb_PrimitiveLine.delete('a04754eeb6a69d56'); log.push('del L2 jump'); }
catch(e){ err.push('delL2 '+String(e&&e.message||e).slice(0,60)); }
// 3) 删两个过孔
for(const id of ['72ce5a71f6cc7674','f9c76c8a2b9aa64f']){
  try{ await eda.pcb_PrimitiveVia.delete(id); log.push('del via '+id); }
  catch(e){ err.push('delVia '+id+' '+String(e&&e.message||e).slice(0,60)); }
}
// 4) 竖线起点从 y=12.2 延到 y=8.385（pad1 高度），保持 x=89.635
try{
  await eda.pcb_PrimitiveLine.modify('6941f313fd018875',{startY:8.385*U, lineWidth:mil(0.6)});
  log.push('vert straightened to y=8.385');
}catch(e){ err.push('modify vert '+String(e&&e.message||e).slice(0,80)); }

// 5) 新增三段：pad1->竖线 横接 / C5 +5V / C5 GND
const news=[
 L(88.534,8.385, 89.635,8.385, 0.6,'+5V',1),
 L(89.479,6.401, 88.534,8.385, 0.5,'+5V',1),
 L(90.320,6.401, 91.255,8.385, 0.5,'GND',1),
];
for(const [x1,y1,x2,y2,w,net,lay] of news){
  try{
    const r=await eda.pcb_PrimitiveLine.create('',lay,{x1:x1*U,y1:y1*U,x2:x2*U,y2:y2*U},mil(w),net);
    log.push({new:net,id:r&&r.primitiveId?r.primitiveId:'ok'});
  }catch(e){ err.push({new:net,e:String(e&&e.message||e).slice(0,90)}); }
}
// 6) 顺带把 L2 长斜线回原宽（0.6 时撞铺铜/过孔）
try{ await eda.pcb_PrimitiveLine.modify('21274fe27c927aea',{lineWidth:mil(0.432)}); log.push('L2 diag -> 0.432'); }
catch(e){ err.push('L2 '+String(e&&e.message||e).slice(0,60)); }

await eda.pcb_Document.save();
return {log,err};
