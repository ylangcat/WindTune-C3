const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const errs=[];
let padsRaw=null, linesRaw=null;
try{ padsRaw=await eda.pcb_PrimitivePad.getAll(); }catch(e){errs.push('pad:'+e.message);}
try{ linesRaw=await eda.pcb_PrimitiveLine.getAll(); }catch(e){errs.push('line:'+e.message);}
if(!padsRaw||!linesRaw) return {errs, nPad:padsRaw?padsRaw.length:null, nLine:linesRaw?linesRaw.length:null};
const PWR=/^(\+5V|\+3V3|VSYS|VBAT|VBAT_PROT|BAT_NEG|GND)$/i;
const pads=padsRaw.map(p=>({c:p.primitiveId,net:p.net||'',x:mm(p.x),y:mm(p.y)}));
const lines=linesRaw.map(l=>{
  const x1=mm(l.startX),y1=mm(l.startY),x2=mm(l.endX),y2=mm(l.endY);
  return {id:l.primitiveId,net:l.net||'',L:l.layer,w:mm(l.lineWidth),
    x1,y1,x2,y2,len:+Math.hypot(x2-x1,y2-y1).toFixed(2)};
});
const thin=lines.filter(l=>PWR.test(l.net)&&l.w<0.46&&l.len>2)
  .sort((a,b)=>b.len-a.len);
const near=l=>{ let best=99;
  for(const p of pads){ if(p.net!==l.net) continue;
    best=Math.min(best,Math.hypot(p.x-l.x1,p.y-l.y1),Math.hypot(p.x-l.x2,p.y-l.y2)); }
  return +best.toFixed(2); };
const thinOut=thin.map(l=>({net:l.net,w:+l.w.toFixed(3),len:l.len,padNear:near(l),x1:l.x1,y1:l.y1,x2:l.x2,y2:l.y2}));
const agg={};
lines.filter(l=>PWR.test(l.net)).forEach(l=>{
  agg[l.net]=agg[l.net]||{}; const k=l.w.toFixed(2);
  agg[l.net][k]=+( (agg[l.net][k]||0)+l.len ).toFixed(1); });
const box={x1:73,x2:97,y1:3,y2:33};
const inB=(x,y)=>x>box.x1&&x<box.x2&&y>box.y1&&y<box.y2;
return {nPad:pads.length, nLine:lines.length, thinOut, agg,
  localPads:pads.filter(p=>inB(p.x,p.y)),
  localLines:lines.filter(l=>inB(l.x1,l.y1)||inB(l.x2,l.y2))
    .map(l=>({net:l.net,L:l.L,w:+l.w.toFixed(3),x1:l.x1,y1:l.y1,x2:l.x2,y2:l.y2,len:l.len}))};
