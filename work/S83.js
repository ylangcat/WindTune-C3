const M=39.3700787, X=v=>+(v*M).toFixed(4);
const log=[],err=[];
const PTS=[[3, 10], [3, 30], [3, 47], [3, 61], [8, 66], [26, 66], [54, 66], [64, 66], [94, 66], [10, 3], [33, 3], [55, 3], [86, 3], [97, 5], [97, 65], [2, 5], [43, 45], [80, 45], [72.5, 18], [94, 20], [24, 11], [13, 59], [94, 52], [50, 34], [55, 34], [80, 47]];
for(const [x,y] of PTS){
  try{ const v=await eda.pcb_PrimitiveVia.create('GND',X(x),X(y),X(0.3),X(0.6));
       log.push((x+','+y)+' '+((v&&v.getState_PrimitiveId)?v.getState_PrimitiveId().slice(0,8):'ok')); }
  catch(e){ err.push(x+','+y+' '+String(e&&e.message||e).slice(0,90)); }
  await new Promise(z=>setTimeout(z,90));
}
await new Promise(z=>setTimeout(z,400));
await eda.pcb_Document.save();
return {n:log.length,err,log};
