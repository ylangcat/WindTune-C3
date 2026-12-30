const M=39.3700787, mm=v=>+(v/M).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y),rot:c.rotation})).sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if((pid||'').indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({
  id:p.primitiveId,c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',
  x:mm(p.x),y:mm(p.y),L:p.layer,pad:p.pad||null}));
const out={};
out.comps=own.filter(c=>['C1','C2','R9','R10','U2'].includes(c.d));
out.pads=pads.filter(p=>['C1','C2','R9','R10','U2','?'].includes(p.c)&&p.x>84&&p.y>32&&p.y<46);
out.pam=pads.filter(p=>p.net==='PAM_L'||p.net==='PAM_R');
out.mono=pads.filter(p=>p.net==='MONO').map(p=>({c:p.c,n:p.n,x:p.x,y:p.y}));
return out;
