const log=[];
for(const k of ['pad2','pad3','pad4','pad6','pad7','pad8']){
 const id='bf26f3e942faeb8d'+k;
 try{ await eda.pcb_PrimitivePad.modify(id,{pad:['ELLIPSE',66.9,66.9]}); log.push({ok:k}); }catch(e){ log.push({e:String(e).slice(0,90),k}); }
}
await new Promise(r=>setTimeout(r,700));
const U=39.3700787,mm=v=>+(v/U).toFixed(2);
return {log, chk:(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf('bf26f3e942faeb8d')===0).map(p=>({n:p.padNumber,x:mm(p.x),y:mm(p.y),pad:p.pad}))};