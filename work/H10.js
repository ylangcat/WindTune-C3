const M=39.3700787, X=v=>v*M, mm=v=>+(v/M).toFixed(3);
const log=[], err=[];
try{ await eda.pcb_PrimitiveComponent.modify('acdd594c5332cf67',{x:X(95.0),y:X(12.5),rotation:180}); log.push('R9 -> 95.0,12.5 rot180'); }
catch(e){ err.push('R9: '+e); }
try{ await eda.pcb_PrimitiveComponent.modify('65baa3ace5f9d884',{x:X(95.0),y:X(16.5),rotation:180}); log.push('R10 -> 95.0,16.5 rot180'); }
catch(e){ err.push('R10: '+e); }
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if((pid||'').indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y)}));
return {log,err,comps:own.filter(c=>['R9','R10'].includes(c.d)),
  pads:pads.filter(p=>['R9','R10'].includes(p.c)).sort((a,b)=>(a.c+a.n).localeCompare(b.c+b.n))};
