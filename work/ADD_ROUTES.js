const M=39.3700787, X=v=>+(v*M).toFixed(4), mm=v=>+(v/M).toFixed(3);
const log=[],err=[];
const LINES=[
  // C26 +5V -> D2.1 (+5V)
  ['+5V',1,95.58,53.8, 95.58,56.4, 0.40],
  ['+5V',1,95.58,56.4, 96.431,56.4, 0.40],
  // C26 GND -> via
  ['GND',1,96.421,53.8, 96.421,52.7, 0.40],
  // C27 +3V3 -> existing +3V3 trace
  ['+3V3',1,35.87,69.149, 36.85,68.84, 0.45],
  // C27 GND -> via
  ['GND',1,35.029,69.149, 34.25,69.149, 0.30],
];
for(const [net,lay,x1,y1,x2,y2,w] of LINES){
  try{ const r=await eda.pcb_PrimitiveLine.create(net,lay,X(x1),X(y1),X(x2),X(y2),X(w),false);
       const id=r&&(r.primitiveId|| (r.getState_PrimitiveId&&r.getState_PrimitiveId()));
       log.push('line '+net+' '+w+' id='+id);
  }catch(e){ err.push('line '+net+' '+String(e&&e.message||e).slice(0,120)); }
  await new Promise(z=>setTimeout(z,150));
}
const VIAS=[
  ['GND',96.421,52.7,0.3,0.6],
  ['GND',34.25,69.149,0.3,0.6],
];
for(const [net,x,y,dr,dp] of VIAS){
  try{ const v=await eda.pcb_PrimitiveVia.create(net,X(x),X(y),X(dr),X(dp));
       log.push('via '+net+' @'+x+','+y+' id='+(v&&v.primitiveId));
  }catch(e){ err.push('via '+net+' '+String(e&&e.message||e).slice(0,120)); }
  await new Promise(z=>setTimeout(z,150));
}
await new Promise(z=>setTimeout(z,500));
try{ await eda.pcb_Document.save(); log.push('saved'); }catch(e){ err.push('save '+String(e).slice(0,100)); }
return {log,err};
