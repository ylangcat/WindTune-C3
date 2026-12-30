const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const comps=await eda.pcb_PrimitiveComponent.getAll();
const own=[];
for(const c of comps){ own.push({id:c.primitiveId,d:c.designator,x:mm(c.x),y:mm(c.y)}); }
own.sort((a,b)=>b.id.length-a.id.length);
const findComp=pid=>{ for(const c of own){ if(pid.indexOf(c.id)===0) return c.d; } return '?'; };
return pads.filter(p=>{const x=p.x/U,y=p.y/U; return x>52&&x<101&&y>2&&y<52;})
  .map(p=>({c:findComp(p.primitiveId||''),n:String(p.padNumber),net:p.net||'',x:mm(p.x),y:mm(p.y),
     L:p.layer,pad:JSON.stringify(p.pad),hole:p.holeSize?mm(p.holeSize):0,id:p.primitiveId}))
  .sort((a,b)=> a.c.localeCompare(b.c,undefined,{numeric:true}) || (+a.n-+b.n));
