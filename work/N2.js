const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=comps.map(c=>({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y),
  op:c.otherProperty||null, name:c.name, fp:(c.footprint&&c.footprint.name)||''}))
  .sort((a,b)=>b.id.length-a.id.length);
const dc=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return '?'; };
const pads=(await eda.pcb_PrimitivePad.getAll()).map(p=>({
  pid:p.primitiveId,c:dc(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',
  x:mm(p.x),y:mm(p.y),L:p.layer}));
const byComp={};
pads.forEach(p=>{ (byComp[p.c]=byComp[p.c]||[]).push(p); });
const res={};
for(const k in byComp){ res[k]={pads:byComp[k].map(p=>p.n+':'+p.net+'@'+p.x+','+p.y), pos:[own.find(o=>o.d===k)?.x,own.find(o=>o.d===k)?.y]}; }
const detail=own.filter(c=>/^[CR]/.test(c.d)).map(c=>({d:c.d,fp:c.fp,x:c.x,y:c.y,op:c.op}));
return {res, detail};
