const U=39.3700787, M=v=>v*U;
const out={};
try{
  const r=await eda.pcb_Document.getPrimitivesInRegion(M(72),M(7),M(95),M(28));
  const arr=Array.isArray(r)?r:(r&&r.primitives)||[];
  out.n=arr.length;
  out.types={};
  out.sample=[];
  for(const z of arr){
    const t=z.primitiveType||'?';
    out.types[t]=(out.types[t]||0)+1;
    if(out.sample.length<6) out.sample.push({t, keys:Object.keys(z).slice(0,14), s:JSON.stringify(z).slice(0,220)});
  }
  out.nonPad=arr.filter(z=>z.primitiveType!=='Pad').map(z=>({t:z.primitiveType,layer:z.layer,id:String(z.primitiveId).slice(0,12),s:JSON.stringify(z).slice(0,200)})).slice(0,12);
}catch(e){ out.err=String(e).slice(0,160); }
return out;
