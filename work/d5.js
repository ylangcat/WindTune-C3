const U=39.3700787, mm=v=>+(v/U).toFixed(2);
const pads=await eda.pcb_PrimitivePad.getAll();
const comps=await eda.pcb_PrimitiveComponent.getAll();
const byId={}; for(const c of comps) byId[c.primitiveId]=c.designator;
const inA=(x,y)=>x>58&&x<100&&y>3&&y<45;
return pads.filter(p=>inA(p.x/U,p.y/U)).map(p=>{
  const cid=(p.primitiveId||'').replace(/[^0-9a-f]/g,'').slice(0,16);
  let d='';
  for(const c of comps){ if((p.primitiveId||'').indexOf(c.primitiveId)===0){ d=c.designator; break; } }
  return {d:d||'?',num:String(p.padNumber),x:mm(p.x),y:mm(p.y),net:p.net||'',pad:JSON.stringify(p.pad)};
}).sort((a,b)=> a.d.localeCompare(b.d) || (+a.num-+b.num));
