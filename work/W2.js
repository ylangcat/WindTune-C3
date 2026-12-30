const U=39.3700787, toMil=mm=>mm*U;
const jobs=[
 // id, 目标mm, 说明
 ['050f359dadee09d1',0.60,'+5V pad1->C5 斜线'],
 ['20214391f4fac858',0.60,'+5V C5->via 竖线'],
 ['21274fe27c927aea',0.80,'+5V L2 长斜线 17.6mm'],
 ['6941f313fd018875',0.60,'+5V 竖线 x=89.635'],
 ['821c4f834ac01fcf',0.60,'+5V 竖线顶横段'],
 ['f2da7971490775ee',0.80,'+5V 横线 19mm'],
 ['6ddd9bb7935d87b5',0.60,'GND 电源座左段'],
 ['5d0f2b6229876ce2',0.60,'GND 电源座左段2'],
 ['0a768857b81cccbf',0.60,'GND 模块地干线 13.6mm'],
 ['ed0ca5d703e636d1',0.60,'GND 模块地支线'],
];
const res=[];
for(const [id,w,note] of jobs){
  let err=null, before=null, after=null;
  try{
    const b=await eda.pcb_PrimitiveLine.get(id);
    before=+(b.lineWidth/U).toFixed(3);
    await eda.pcb_PrimitiveLine.modify(id,{lineWidth:toMil(w)});
    const a=await eda.pcb_PrimitiveLine.get(id);
    after=+(a.lineWidth/U).toFixed(3);
  }catch(e){ err=String(e&&e.message||e); }
  res.push({note,before,after,target:w,err});
}
await eda.pcb_Document.save();
return {res};
