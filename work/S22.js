const U=39.3700787, X=v=>v*U;
const log=[],err=[];
const news=[
 ['+5V',1, 88.534,8.385, 89.635,8.385, 0.6],
 ['+5V',1, 89.479,6.401, 88.534,8.385, 0.5],
 ['GND',1, 90.320,6.401, 91.255,8.385, 0.5],
];
for(const [net,lay,x1,y1,x2,y2,w] of news){
  try{
    const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
    log.push({net,id:r&&r.getState_PrimitiveId?r.getState_PrimitiveId():'ok'});
  }catch(e){ err.push({net,e:String(e&&e.message||e).slice(0,90)}); }
}
await eda.pcb_Document.save();
return {log,err};
