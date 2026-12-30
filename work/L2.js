const M=39.3700787, log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const near=(a,b,t)=>Math.abs(a-b)<t;
const R1=v=>+v.toFixed(3);

// ---------- 1. 删掉不对齐的贴片 9 号盘 ----------
let pads=await eda.pcb_PrimitivePad.getAll()||[];
const old9=pads.find(p=>near(p.x/M,74.419,0.06)&&near(p.y/M,10.160,0.06));
if(old9){
  try{ await eda.pcb_PrimitivePad.delete(old9.primitiveId); log.push('del 旧9号盘 SMD L'+old9.layer); }
  catch(e){ err.push('del9: '+String(e).slice(0,120)); }
}else err.push('未找到旧9号盘');
await sleep(400);

// ---------- 2. 删掉 pad3 上方那段 MONO 竖线（中间孔要改 GND） ----------
const lines=await eda.pcb_PrimitiveLine.getAll()||[];
let cut=0;
for(const l of lines){
  const a=[l.startX/M,l.startY/M], b=[l.endX/M,l.endY/M];
  const isStub=(near(a[0],77.381,0.02)&&near(a[1],10.279,0.02)&&near(b[0],77.381,0.02)&&near(b[1],8.600,0.02))
            || (near(b[0],77.381,0.02)&&near(b[1],10.279,0.02)&&near(a[0],77.381,0.02)&&near(a[1],8.600,0.02));
  if(isStub && l.net==='MONO'){
    try{ await eda.pcb_PrimitiveLine.delete(l.primitiveId); log.push('del MONO 竖线 77.381 10.279->8.600'); cut++; }
    catch(e){ err.push('delLine: '+String(e).slice(0,120)); }
    await sleep(200);
  }
}
if(!cut) err.push('未找到 pad3 的 MONO 竖线');

// ---------- 3. 新建对齐的通孔 9 号盘（L 输入，接 MONO） ----------
const X9=74.882, Y=10.279;
try{
  await eda.pcb_PrimitivePad.create(12,'9',X9*M,Y*M,0,
    ['ELLIPSE',66.9,66.9],'MONO',['ROUND',39.37],0,0,0,true,1);
  log.push('new 9号盘 通孔 MONO ('+X9+','+Y+')');
}catch(e){ err.push('create9: '+String(e).slice(0,160)); }
await sleep(500);

// ---------- 4. 中间孔改 GND ----------
pads=await eda.pcb_PrimitivePad.getAll()||[];
const mid=pads.find(p=>near(p.x/M,77.381,0.03)&&near(p.y/M,10.279,0.03));
if(mid){
  try{
    await eda.pcb_PrimitiveComponent.modify;
  }catch(e){}
  try{
    await eda.pcb_PrimitivePad.modify(mid.primitiveId,{net:'GND'});
    log.push('set pad3 net -> GND');
  }catch(e){ err.push('modifyNet: '+String(e).slice(0,160)); }
}else err.push('未找到中间孔 pad3');
await sleep(400);

// ---------- 5. 补 MONO 到 9 号盘的走线 ----------
const MK=[[X9,Y,X9,8.600],[X9,8.600,77.381,8.600]];
for(const [x1,y1,x2,y2] of MK){
  try{ await eda.pcb_PrimitiveLine.create('MONO',1,x1*M,y1*M,x2*M,y2*M,0.25*M); log.push('MONO ('+x1+','+y1+')->('+x2+','+y2+')'); }
  catch(e){ err.push('line: '+String(e).slice(0,120)); }
  await sleep(200);
}
await sleep(600);

// ---------- 6. 复核三孔 ----------
pads=await eda.pcb_PrimitivePad.getAll()||[];
const trio=pads.filter(p=>near(p.y/M,10.279,0.05)&&p.x/M<82).sort((a,b)=>a.x-b.x)
  .map(p=>({n:p.padNumber,net:p.net,x:R1(p.x/M),y:R1(p.y/M),L:p.layer,pad:JSON.stringify(p.pad),hole:JSON.stringify(p.hole),mt:p.metallization}));
const quad=pads.filter(p=>near(p.y/M,25.281,0.05)).sort((a,b)=>a.x-b.x)
  .map(p=>({n:p.padNumber,net:p.net,x:R1(p.x/M),y:R1(p.y/M),L:p.layer,pad:JSON.stringify(p.pad)}));
const pwr=pads.filter(p=>near(p.y/M,10.279,0.05)&&p.x/M>85).sort((a,b)=>a.x-b.x)
  .map(p=>({n:p.padNumber,net:p.net,x:R1(p.x/M),y:R1(p.y/M)}));
return {log,err,trio,quad,pwr,total:pads.length};
