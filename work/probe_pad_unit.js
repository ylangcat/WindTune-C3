const U=39.3700787;
const id='905a1d8193c4da1f'; // U3 pad9 MONO @75.006,8.384
const before=await eda.pcb_PrimitivePad.get(id);
const dump=p=>({pad:p.getState_Pad?p.getState_Pad():p.pad, hole:p.getState_Hole?p.getState_Hole():p.hole,
  x:p.getState_X?+(p.getState_X()/U).toFixed(3):p.x, y:p.getState_Y?+(p.getState_Y()/U).toFixed(3):p.y,
  net:p.getState_Net?p.getState_Net():p.net, n:String(p.getState_PadNumber?p.getState_PadNumber():p.padNumber),
  L:p.getState_Layer?p.getState_Layer():p.layer});
const b=dump(before);
// 试验 A：宽度按 mm、高度按 mil 写（1.6mm 圆盘）
let errA=null;
try{ await eda.pcb_PrimitivePad.modify(id,{pad:['ELLIPSE',1.6,63.0]}); }catch(e){ errA=String(e&&e.message||e); }
const after=await eda.pcb_PrimitivePad.get(id);
const a=dump(after);
return {before:b, afterModifyMm_and_mil:a, errA};
