const log=[];
let cp=null;
try{ cp=await eda.pcb_MathPolygon.createComplexPolygon(['R',12,2744,3913,2732,0,0]); log.push({cp:!!cp, keys:cp&&Object.keys(cp)}); }
catch(e){ log.push({e1:String(e).slice(0,150)}); }
if(cp){
  for(const [name,fn] of [
    ['pos',()=>eda.pcb_PrimitivePour.create('GND',2,cp)],
    ['obj',()=>eda.pcb_PrimitivePour.create({net:'GND',layer:2,complexPolygon:cp})],
  ]){
    try{ const r=await fn(); log.push({name,ok:1,id:r&&r.primitiveId}); break; }
    catch(e){ log.push({name,e:String(e).slice(0,150)}); }
  }
}
await new Promise(r=>setTimeout(r,1500));
const p=await eda.pcb_PrimitivePour.getAll();
return {log, n:p.length, ids:p.map(x=>x.primitiveId)};
