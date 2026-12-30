const U=39.3700787, mm=v=>+(v/U).toFixed(2);
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){}
const vs=(det&&det.violations)||[];
const ids=new Set(); vs.forEach(x=>{ids.add(x.obj1); ids.add(x.obj2);});
const idx={};
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  idx[c.primitiveId]='器件 '+c.designator;
  try { for (const p of await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId)) idx[p.primitiveId]='焊盘 '+c.designator+'.'+p.padNumber+' net='+p.net+' ('+mm(p.x)+','+mm(p.y)+')'; } catch(e){}
}
for (const l of await eda.pcb_PrimitiveLine.getAll()) idx[l.primitiveId]='线 '+l.net+' L'+l.layer+' w'+Math.round(l.lineWidth)+' ('+mm(l.startX)+','+mm(l.startY)+')->('+mm(l.endX)+','+mm(l.endY)+')';
for (const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId]='过孔 '+(v.net||'NPTH')+'('+mm(v.x)+','+mm(v.y)+')';
try { for (const r of await eda.pcb_PrimitiveRegion.getAll()) idx[r.primitiveId]='禁铜区/Region '+JSON.stringify(r.ruleType||r.type||'') ; } catch(e){}
try { for (const p of await eda.pcb_PrimitivePour.getAll()) idx[p.primitiveId]='铺铜 net='+p.net+' L'+p.layer; } catch(e){}
try { for (const p of await eda.pcb_PrimitivePolyline.getAll()) idx[p.primitiveId]='多段线 L'+p.layer; } catch(e){}
try { for (const f of await eda.pcb_PrimitiveFill.getAll()) idx[f.primitiveId]='填充 net='+(f.net||''); } catch(e){}
return { n:vs.length, list: vs.map(x=>({
  type:x.errorType, rule:x.ruleName,
  pos:[mm(x.position.x), mm(x.position.y)],
  o1:x.obj1, d1:idx[x.obj1]||'(未知)', t1:x.obj1Type,
  o2:x.obj2, d2:idx[x.obj2]||'(未知)', t2:x.obj2Type,
  clr:x.clearance, minD:x.minDistance, explain:x.explanation
})) };
