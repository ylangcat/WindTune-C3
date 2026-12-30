const M=39.3700787, U=M, mm=v=>+(v/U).toFixed(3);
const log=[];
const CID='bf26f3e942faeb8d';
const snap=async()=>{ const ps=(await eda.pcb_PrimitivePad.getAll()).filter(p=>(p.primitiveId||'').indexOf(CID)===0); return ps.map(p=>({n:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||''})); };
log.push({before:await snap()});
// 试：解绑封装
try{ await eda.pcb_PrimitiveComponent.modify(CID,{footprint:null}); log.push('detached'); }
catch(e){ log.push({detachErr:String(e).slice(0,120)}); }
await new Promise(r=>setTimeout(r,800));
log.push({afterDetach:await snap()});
// 试移动 pad1 1mm
try{ await eda.pcb_PrimitivePad.modify(CID+'pad1',{x:79.943*M}); log.push('moved'); }catch(e){ log.push({mvErr:String(e).slice(0,100)}); }
await new Promise(r=>setTimeout(r,600));
log.push({afterMove:await snap()});
await eda.pcb_Document.save();
return {log};
