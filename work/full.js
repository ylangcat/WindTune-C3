const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const lines = await eda.pcb_PrimitiveLine.getAll();
const stat={};
for (const l of lines){ const k=l.net||'(NC)'; (stat[k]=stat[k]||[]).push(Math.round(l.lineWidth*10)/10); }
const w={}; const cnt={};
for (const k of Object.keys(stat)) { w[k]=[...new Set(stat[k])].sort((a,b)=>a-b); cnt[k]=stat[k].length; }
let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){}
const vs = ((det&&det.violations)||[]).map(x=>({
  rule:x.ruleName, type:x.errorType, pos:{x:+(x.position.x/U).toFixed(2), y:+(x.position.y/U).toFixed(2)},
  o1:x.obj1, t1:x.obj1Type, o2:x.obj2, t2:x.obj2Type, clr:x.clearance, minD:x.minDistance
}));
// 解析违规对象
const idx={};
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  idx[c.primitiveId]='器件 '+c.designator;
  try { for (const p of await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.primitiveId)) idx[p.primitiveId]='焊盘 '+c.designator+'.'+p.padNumber+' net='+p.net; } catch(e){}
}
for (const l of lines) idx[l.primitiveId]='线 '+l.net+' L'+l.layer+' w'+Math.round(l.lineWidth)+' ('+mm(l.startX)+','+mm(l.startY)+')->('+mm(l.endX)+','+mm(l.endY)+')';
for (const v of await eda.pcb_PrimitiveVia.getAll()) idx[v.primitiveId]='过孔 '+(v.net||'NPTH')+'('+mm(v.x)+','+mm(v.y)+')';
const vsd = vs.map(x=>({ ...x, d1: idx[x.o1]||'?', d2: idx[x.o2]||'?' }));
return { w, cnt, nLine:lines.length, vs: vsd };
