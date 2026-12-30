const M=39.3700787, X=v=>v*M;
const probe=async(x,y)=>{
  try{ const r=await eda.pcb_Document.getPrimitiveAtPoint(X(x),X(y));
    return {at:[x,y], hit: (r||[]).map(z=>({t:z.primitiveType,id:z.primitiveId,name:z.regionName||z.net||'',L:z.layer}))};
  }catch(e){ return {at:[x,y],err:String(e).slice(0,80)}; }
};
const pts=[[94.0,45.0],[94.0,46.20],[94.0,43.80],[94.0,44.0],[94.0,26.0],[94.0,24.0],[90.5,45.0],[88.2,43.5]];
const out=[];
for(const p of pts) out.push(await probe(p[0],p[1]));
return out;
