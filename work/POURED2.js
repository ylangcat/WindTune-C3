const U=39.3700787;
const ps=await eda.pcb_PrimitivePoured.getAll();
const out=[];
for(const p of ps){
  const fills=(p.pourFills||[]).map(f=>({layer:f.layer, pid:f.primitiveId, poly:f.path&&f.path.complexPolygon?f.path.complexPolygon:null}));
  out.push({layer:p.layer, id:p.primitiveId, nf:fills.length, fills});
}
return JSON.stringify(out);
