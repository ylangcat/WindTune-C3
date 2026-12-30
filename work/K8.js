const M=39.3700787, X=v=>v*M, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const mk=async(net,lay,a,b,c,d,w,tag)=>{
  try{ await eda.pcb_PrimitiveLine.create(net,lay,X(a),X(b),X(c),X(d),X(w)); log.push(tag); }
  catch(e){ err.push(tag+': '+String(e).slice(0,100)); }
  await sleep(160);
};

// ---- 先建新线 ----
// +5V: U3.1 -> 右移 1mm -> 竖直下行（穿 U3.7/U3.8 间隙）-> 过孔
await mk('+5V',1, 89.380,10.279, 90.380,10.279, 0.45,'V5-a');
await mk('+5V',1, 90.380,10.279, 90.380,29.032, 0.45,'V5-b');
await mk('+5V',1, 90.380,29.032, 90.400,29.032, 0.45,'V5-c');
// GND: SMA 地脚 -> 竖直上行截到 C5 地焊盘（不再穿 U3.8）
await mk('GND',1, 92.190,41.730, 92.190,29.210, 0.25,'G-a');
await mk('GND',1, 92.190,29.210, 91.859,29.210, 0.25,'G-b');
await sleep(600);

// ---- 再删旧线/旧孔 ----
const KILL_LINE=['5d596a88ffd0a1b2','1f23fcb72c7dc600','f97ac80b3e6521e5'];
for(const id of KILL_LINE){
  try{ await eda.pcb_PrimitiveLine.delete(id); log.push('delL '+id.slice(0,8)); }
  catch(e){ err.push('delL '+id.slice(0,8)+': '+String(e).slice(0,80)); }
  await sleep(200);
}
await sleep(400);
try{ await eda.pcb_PrimitiveVia.delete('2c9ab3ee39ee90c2'); log.push('delV +5V@padtop'); }
catch(e){ err.push('delV: '+String(e).slice(0,80)); }
await sleep(700);
const L=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
const V=(await eda.pcb_PrimitiveVia.getAll()||[]).length;
return {log,err,lines:L,vias:V};
