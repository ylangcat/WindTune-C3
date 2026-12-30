const M=39.3700787, X=v=>v*M;
const out={};
const pours=await eda.pcb_PrimitivePour.getAll();
out.nP=pours.length;
if(pours[0]){
  out.keys=Object.keys(pours[0]);
  out.simple=JSON.stringify(pours[0]).slice(0,300);
  try{ out.src=pours[0].complexPolygon.getSourceStrictComplex(); }catch(e){ out.srcErr=String(e).slice(0,80); }
}
const probe=async(x,y)=>{
  try{ const r=await eda.pcb_Document.getPrimitiveAtPoint(X(x),X(y));
    const arr=Array.isArray(r)?r:(r?[r]:[]);
    return [x,y,arr.map(z=>z?((z.primitiveType||'?')+':'+(z.net||z.text||'')+':L'+z.layer):'null')];
  }catch(e){ return [x,y,'ERR '+String(e).slice(0,50)]; }
};
out.pts=[];
for(const p of [[60,50],[92,45],[90,45],[88.3,43.6],[87.5,42.8],[86.5,42.1],[85.5,42.1],[88.3,42.9],[88.3,44.3],[94,46.2],[84,43],[86,41],[90,41.5]]) out.pts.push(await probe(p[0],p[1]));
// 图层枚举
try{ out.layers=JSON.stringify(await eda.pcb_Document.getLayerList ? await eda.pcb_Document.getLayerList() : null).slice(0,500); }catch(e){ out.layersErr=String(e).slice(0,60); }
return out;
