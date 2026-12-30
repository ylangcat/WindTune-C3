const M=39.3700787, X=v=>v*M;
const PCB='5a0ce3175f7b723a';
const log=[];
// ---------- 1. 删除旧走线 ----------
const killNets=/^(SPK_L-|SPK_L\+|SPK_R\+|SPK_R-|MONO|PAM_L|PAM_R)$/;
const killIds=new Set(['3371f0d68d1fc166','347f6afa83c3b60a','8a745b44638e7e05','02b1d8a181a1e1c2','fb9d161ee97734a3']);
const lines=await eda.pcb_PrimitiveLine.getAll();
let del=0;
for(const l of lines){
  if(killNets.test(l.net||'') || killIds.has(l.primitiveId)){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); del++; }catch(e){ log.push({dl:String(e).slice(0,60)}); }
  }
}
log.push({deletedLines:del});
// 删除旧过孔（SPK / PAM）
for(const id of ['3c6518a95bb2c4f4','e695f4efb7bfa6f1','fff8390bdf43e9b3','2a0282522ae80690']){
  try{ await eda.pcb_PrimitiveVia.delete(id); }catch(e){}
}
await new Promise(r=>setTimeout(r,600));

// ---------- 2. 移动 U3 并重排焊盘 ----------
try{ await eda.pcb_PrimitiveComponent.modify('bf26f3e942faeb8d',{x:82.88*M, y:17.78*M}); log.push('comp->82.88,17.78'); }
catch(e){ log.push({ce:String(e).slice(0,80)}); }
await new Promise(r=>setTimeout(r,400));
const PAD=[
 ['pad1',89.38,10.28],['pad2',74.38,10.28],['pad3',77.38,10.28],['pad4',79.88,10.28],
 ['pad5',74.38,25.28],['pad6',77.38,25.28],['pad7',88.38,25.28],['pad8',91.38,25.28],
];
// 2a 先统一几何（圆形 1.7mm / 孔 1.1mm）
for(const [k] of PAD){
  try{ await eda.pcb_PrimitivePad.modify('bf26f3e942faeb8d'+k,{pad:['ELLIPSE',66.9,66.9], hole:['ROUND',43.308]}); }
  catch(e){ log.push({pg:String(e).slice(0,60),k}); }
}
await new Promise(r=>setTimeout(r,400));
// 2b 再设坐标
for(const [k,x,y] of PAD){
  try{ await eda.pcb_PrimitivePad.modify('bf26f3e942faeb8d'+k,{x:X(x), y:X(y)}); }
  catch(e){ log.push({pp:String(e).slice(0,60),k}); }
}
await new Promise(r=>setTimeout(r,600));

// ---------- 3. 第 9 个孔（模块 "-" 电源地）用 GND 过孔当焊盘 ----------
try{
  const v=await eda.pcb_PrimitiveVia.create('GND', X(91.88), X(10.28), 43.308, 66.9);
  log.push({via9:v&&v.primitiveId});
}catch(e){ log.push({v9:String(e).slice(0,120)}); }

await new Promise(r=>setTimeout(r,600));
const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const chk=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0)
  .map(p=>({n:p.padNumber,x:mm(p.x),y:mm(p.y),net:p.net||'',pad:JSON.stringify(p.pad),hole:JSON.stringify(p.hole)}))
  .sort((a,b)=>+a.n-+b.n);
return {log, chk, nLines:(await eda.pcb_PrimitiveLine.getAll()).length, nVia:(await eda.pcb_PrimitiveVia.getAll()).length};
