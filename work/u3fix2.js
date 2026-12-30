const M=39.3700787;
const log=[];
// 1) 元件回位
try{ await eda.pcb_PrimitiveComponent.modify('bf26f3e942faeb8d',{x:79.88*M, y:17.78*M}); log.push('comp moved'); }catch(e){ log.push({ce:String(e).slice(0,120)}); }
await new Promise(r=>setTimeout(r,500));
// 2) 逐个焊盘设绝对坐标与尺寸
const P=[
 ['pad1',76.073,11.074,'RECT'],
 ['pad2',78.613,11.074,'ELLIPSE'],
 ['pad3',81.153,11.074,'ELLIPSE'],
 ['pad4',83.693,11.074,'ELLIPSE'],
 ['pad5',76.073,24.486,'RECT'],
 ['pad6',78.613,24.486,'ELLIPSE'],
 ['pad7',81.153,24.486,'ELLIPSE'],
 ['pad8',83.693,24.486,'ELLIPSE'],
];
for(const [k,x,y,shape] of P){
  const id='bf26f3e942faeb8d'+k;
  const pad = shape==='RECT' ? ['RECT',66.9,66.9,0] : ['ELLIPSE',1.699,66.9];
  try{ await eda.pcb_PrimitivePad.modify(id,{x:x*M, y:y*M, pad}); log.push({ok:k}); }
  catch(e){ log.push({e:String(e).slice(0,110), k}); }
}
await new Promise(r=>setTimeout(r,900));
const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const chk=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0)
  .map(p=>({n:p.padNumber,x:mm(p.x),y:mm(p.y),pad:p.pad}));
return {log, chk};
