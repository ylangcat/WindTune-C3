const U=39.3700787, X=v=>v*U, W=v=>v*U;
const log=[],err=[];
// 1) 删原 MONO 长横线 (80.275,11.2)->(94,11.2)
try{ await eda.pcb_PrimitiveLine.delete('671718901698f7b3'); log.push('del MONO long'); }
catch(e){ err.push('del '+String(e&&e.message||e).slice(0,60)); }
// 2) 左半段 L1
try{ const r=await eda.pcb_PrimitiveLine.create('MONO',1,X(80.275),X(11.2),X(88.75),X(11.2),W(0.25),false); log.push({l:'MONO左',id:r.getState_PrimitiveId()}); }
catch(e){ err.push('L1左 '+String(e&&e.message||e).slice(0,70)); }
// 3) 过孔 A
try{ const v=await eda.pcb_PrimitiveVia.create('MONO',X(88.75),X(11.2),W(0.3),W(0.6)); log.push({viaA:v.getState_PrimitiveId? v.getState_PrimitiveId():'ok'}); }
catch(e){ err.push('viaA '+String(e&&e.message||e).slice(0,70)); }
// 4) L2 跳线
try{ const r=await eda.pcb_PrimitiveLine.create('MONO',2,X(88.75),X(11.2),X(90.5),X(11.2),W(0.25),false); log.push({l:'L2跳',id:r.getState_PrimitiveId()}); }
catch(e){ err.push('L2 '+String(e&&e.message||e).slice(0,70)); }
// 5) 过孔 B
try{ const v=await eda.pcb_PrimitiveVia.create('MONO',X(90.5),X(11.2),W(0.3),W(0.6)); log.push({viaB:v.getState_PrimitiveId? v.getState_PrimitiveId():'ok'}); }
catch(e){ err.push('viaB '+String(e&&e.message||e).slice(0,70)); }
// 6) 右半段 L1
try{ const r=await eda.pcb_PrimitiveLine.create('MONO',1,X(90.5),X(11.2),X(94.0),X(11.2),W(0.25),false); log.push({l:'MONO右',id:r.getState_PrimitiveId()}); }
catch(e){ err.push('L1右 '+String(e&&e.message||e).slice(0,70)); }
await eda.pcb_Document.save();
return {log,err};
