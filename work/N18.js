const M=39.3700787, X=v=>v*M;
const probe=async(x,y)=>{
  try{ const r=await eda.pcb_Document.getPrimitiveAtPoint(X(x),X(y));
    const arr = Array.isArray(r)? r : (r? [r] : []);
    return {at:[x,y], n:arr.length, d:arr.map(z=>z?({t:z.primitiveType,id:z.primitiveId,name:z.regionName||z.net||'',L:z.layer}):null)};
  }catch(e){ return {at:[x,y],err:String(e).slice(0,90)}; }
};
const pts=[[94.0,45.0],[94.0,46.2],[94.0,43.8],[94.0,44.0],[94.0,26.0],[94.0,24.0],[90.5,45.0],[88.2,43.5],[85.5,42.1]];
const out=[];
for(const p of pts) out.push(await probe(p[0],p[1]));
return out;
