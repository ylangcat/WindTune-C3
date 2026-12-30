const log=[];
// 只改 pad，不传 hole
for(const k of ['pad1','pad2','pad3','pad4','pad5','pad6','pad7','pad8']){
  try{ await eda.pcb_PrimitivePad.modify('bf26f3e942faeb8d'+k,{pad:['ELLIPSE',66.9,66.9]}); }catch(e){ log.push(String(e).slice(0,60)); }
}
await new Promise(r=>setTimeout(r,700));
const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const chk=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0)
  .map(p=>({n:p.padNumber,pad:JSON.stringify(p.pad),x:mm(p.x),y:mm(p.y)}));
return {log, chk};
