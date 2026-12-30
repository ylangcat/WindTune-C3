const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const out={};
// ---- counts ----
const comps=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const lines=await eda.pcb_PrimitiveLine.getAll();
const vias=await eda.pcb_PrimitiveVia.getAll();
const regions=await eda.pcb_PrimitiveRegion.getAll();
const pours=await eda.pcb_PrimitivePour.getAll();
const strs=await eda.pcb_PrimitiveString.getAll();
const attrs=await eda.pcb_PrimitiveAttribute.getAll();
out.counts={comps:comps.length,pads:pads.length,lines:lines.length,vias:vias.length,regions:regions.length,pours:pours.length,strs:strs.length,attrs:attrs.length};
out.pours=pours.map(p=>({net:p.net||'',L:p.layer,id:p.primitiveId}));
out.regions=regions.map(r=>({L:r.layer,rule:r.ruleType}));
// ---- component-pad ownership ----
const own=comps.map(c=>({id:c.primitiveId,d:c.designator})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{for(const c of own){if(pid.indexOf(c.id)===0)return c.d; } return null;};
out.pcb={}; // comp.pad -> net
out.nodc=[];
for(const p of pads){
  let d=dc(p.primitiveId);
  if(!d){ // free pad: locate by component getAllPins? fallback: nearest comp within 15mm with same padNumber
    out.nodc.push({id:p.primitiveId,n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),L:p.layer});
    continue;
  }
  out.pcb[d+'.'+p.padNumber]=(p.net||'');
}
// free pads: attach via pin list of components (getAllPins) if possible
out.freeNet={};
for(const c of comps){
  try{
    const pins=await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId);
    for(const p of pins){ out.pcb[c.designator+'.'+p.padNumber]=(p.net||''); }
  }catch(e){ out.pinErr=String(e).slice(0,120); }
}
// ---- DRC ----
try{
  const d=await eda.pcb_Drc.checkDetailed({});
  const cnt={}; for(const v of (d.violations||[])) cnt[v.errorType]=(cnt[v.errorType]||0)+1;
  out.drc={total:d.totalCount,cnt,viol:(d.violations||[]).map(v=>({e:v.errorType,x:v.position?mm(v.position.x):null,y:v.position?mm(v.position.y):null,t1:v.obj1Type,t2:v.obj2Type,o1:String(v.obj1||'').slice(0,40),o2:String(v.obj2||'').slice(0,40)}))};
}catch(e){ out.drcErr=String(e).slice(0,200); }
// ---- net classes / nets in PCB ----
try{
  const ns=await eda.pcb_Net.getAllNets();
  out.pcbNets=ns.map(n=>n.name||n.net||'?').sort();
}catch(e){ out.pcbNetErr=String(e).slice(0,120); }
// ---- 3D? silk attr keys ----
out.attrKeys={}; for(const a of attrs){ const k=(a.key||'?')+'|'+(a.parentPrimitiveId===undefined?'nopar':String(a.parentPrimitiveId).slice(0,8)); out.attrKeys[k]=(out.attrKeys[k]||0)+1; }
return out;
