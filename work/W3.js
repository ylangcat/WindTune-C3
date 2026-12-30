const U=39.3700787;
const jobs=[
 // id, 目标mm, 说明
 ['21274fe27c927aea',0.60,'+5V L2 斜线 0.8 撞铺铜/过孔 -> 0.6'],
 ['f2da7971490775ee',0.583,'+5V 19mm 横线 0.8 撞 +3V3 -> 回原 0.583'],
 ['6ddd9bb7935d87b5',0.270,'GND 电源座段 0.6 撞 C20 -> 回原'],
 ['5d0f2b6229876ce2',0.270,'GND 电源座段 0.6 撞 C19 -> 回原'],
 ['0a768857b81cccbf',0.500,'GND 模块地干线 0.6 撞 C22.1 -> 0.5'],
 ['ed0ca5d703e636d1',0.360,'GND 支线 0.6 撞 C8/+5V -> 回原 0.36'],
];
const res=[];
for(const [id,w,note] of jobs){
  let err=null;
  try{ await eda.pcb_PrimitiveLine.modify(id,{lineWidth:w*U}); }catch(e){ err=String(e&&e.message||e); }
  const a=await eda.pcb_PrimitiveLine.get(id);
  res.push({note, now:+(a.lineWidth/U).toFixed(3), err});
}
await eda.pcb_Document.save();
return {res};
