const U=39.3700787;
const id='6941f313fd018875'; // +5V 竖线 x=89.635 y12.2..29.03, 当前 0.5
const before=await eda.pcb_PrimitiveLine.get(id);
const b=before||{};
const out={before:+(b.lineWidth/U).toFixed(3)};
let err=null;
try{ await eda.pcb_PrimitiveLine.modify(id,{lineWidth:0.6*U}); }catch(e){ err=String(e&&e.message||e); }
const a=await eda.pcb_PrimitiveLine.get(id);
out.afterWriteMm=+(a.lineWidth/U).toFixed(3);
out.afterRaw=a.lineWidth;
out.err=err;
return out;
