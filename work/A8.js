const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const out={};
const c=(await eda.pcb_PrimitiveComponent.getAll()).find(x=>x.designator==='U3');
out.keys=Object.keys(c);
const clean=JSON.parse(JSON.stringify(c,(k,v)=>typeof v==='function'?'[fn]':v));
out.clean=clean;
// 线/多段线/填充 在模块区域
const pl=(await eda.pcb_PrimitivePolyline.getAll()||[]).map(p=>({id:p.primitiveId,layer:p.layer,w:p.lineWidth,keys:Object.keys(p).slice(0,12)}));
out.polylines=pl.length; out.plSample=pl.slice(0,3);
const fl=(await eda.pcb_PrimitiveFill.getAll()||[]).map(f=>({id:f.primitiveId,layer:f.layer,net:f.net||''}));
out.fills=fl;
return out;
