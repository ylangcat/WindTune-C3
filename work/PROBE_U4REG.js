const M=39.3700787;
const out={cls:Object.keys(eda).filter(k=>/^pcb_Primitive/.test(k))};
try{
  const r=await eda.pcb_Document.getPrimitivesInRegion({x1:29*M,y1:54*M,x2:47*M,y2:70*M});
  out.n=Array.isArray(r)?r.length:typeof r;
  out.sample=(Array.isArray(r)?r:[]).slice(0,80).map(p=>JSON.stringify(p).slice(0,260));
}catch(e){ out.err=String(e).slice(0,200); }
return out;
